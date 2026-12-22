import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

import pytest
from django.core.exceptions import ValidationError
from django.db import close_old_connections, connection
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import Address, User
from apps.cart.models import Cart, CartItem
from apps.cart.services import ShoppingError
from apps.catalog.models import Category
from apps.catalog.services import adjust_stock
from apps.orders.models import InventoryReservation, Order
from apps.orders.services import available, create_order, digest, release, review
from apps.shipping.models import City, CityRate, Province, ProvinceRate
from apps.shipping.services import ShippingError, quote
from tests.test_shopping import customer
from tests.test_storefront import make_product

pytestmark = pytest.mark.django_db


def setup_customer(user, variant, city):
    user.first_name = "نام"
    user.last_name = "خانوادگی"
    user.save()
    address = Address.objects.create(
        owner=user,
        recipient="گیرنده",
        mobile=user.mobile,
        city=city,
        postal_code="0123456789",
        street="خیابان آزمایشی",
    )
    CartItem.objects.create(cart=Cart.objects.create(customer=user), variant=variant, quantity=1)
    return address


@pytest.fixture
def merchandise():
    _, variant = make_product(
        Category.objects.create(name="حلقه", slug="rings"), "order-ring", stock=1
    )
    province = Province.objects.create(name="آزمایشی")
    city = City.objects.create(province=province, name="شهر")
    ProvinceRate.objects.create(province=province, fee=20, free_threshold=200)
    return variant, city


def test_shipping(merchandise):
    _, city = merchandise
    assert quote(city.pk, 199)["fee"] == 20
    assert quote(city.pk, 200)["fee"] == 0
    rate = CityRate.objects.create(city=city, fee=0, enabled=False)
    with pytest.raises(ShippingError):
        quote(city.pk, 1000)
    rate.enabled = True
    rate.save()
    assert quote(city.pk, 0)["fee"] == 0


def test_order_replay_and_cancel(client, merchandise):
    variant, city = merchandise
    user = customer(client)
    address = setup_customer(user, variant, city)
    expected = digest(review(user, address.pk))
    token = uuid.uuid4()
    order = create_order(user, address.pk, token, expected)
    assert order.total == 120
    assert create_order(user, address.pk, token, expected).pk == order.pk
    assert available(variant) == 0
    assert not CartItem.objects.exists()
    with pytest.raises(ValidationError):
        adjust_stock(variant.pk, quantity=0)
    assert client.get(reverse("orders:detail", args=[order.pk])).status_code == 200
    release(order.pk, user)
    release(order.pk, user)
    assert available(variant) == 1
    assert order.history.count() == 2


def test_stale_quote_and_expiry(client, merchandise, monkeypatch):
    variant, city = merchandise
    user = customer(client)
    address = setup_customer(user, variant, city)
    expected = digest(review(user, address.pk))
    ProvinceRate.objects.filter(province=city.province).update(fee=30)
    with pytest.raises(ShoppingError):
        create_order(user, address.pk, uuid.uuid4(), expected)
    assert CartItem.objects.count() == 1 and not Order.objects.exists()
    order = create_order(user, address.pk, uuid.uuid4(), digest(review(user, address.pk)))
    future = order.expires_at + timedelta(seconds=1)
    monkeypatch.setattr(timezone, "now", lambda: future)
    assert available(variant) == 1


@pytest.mark.django_db(transaction=True)
def test_concurrent_last_unit(merchandise):
    assert connection.vendor == "postgresql"
    variant, city = merchandise
    inputs = []
    for mobile in ("09123456789", "09123456788"):
        user = User.objects.create_user(mobile, mobile_verified_at=timezone.now())
        address = setup_customer(user, variant, city)
        inputs.append((user, address.pk, uuid.uuid4(), digest(review(user, address.pk))))

    def run(args):
        close_old_connections()
        try:
            return create_order(*args).pk
        except ShoppingError:
            return None
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(run, inputs))
    assert sum(result is not None for result in results) == 1
    assert (
        Order.objects.count()
        == InventoryReservation.objects.count()
        == CartItem.objects.count()
        == 1
    )


def test_checkout_http(client, merchandise):
    variant, city = merchandise
    assert client.get(reverse("orders:start")).status_code == 302
    user = customer(client)
    address = setup_customer(user, variant, city)
    review_url = reverse("orders:checkout", args=["review"])
    assert client.get(review_url).status_code == 302
    client.post(reverse("orders:checkout", args=["address"]), {"address": address.pk})
    response = client.get(review_url)
    assert response.status_code == 200
    token = response.context["token"]
    response = client.post(review_url, {"token": token, "total": 1})
    assert response.status_code == 302
    order = Order.objects.get()
    assert order.total == 120
    session = client.session
    session.pop("checkout_address", None)
    session.pop("checkout_quote", None)
    session.save()
    assert client.post(review_url, {"token": token}).url == response.url
    assert client.get(reverse("orders:cancel", args=[order.pk])).status_code == 405
    assert client.post(reverse("orders:cancel", args=[order.pk])).status_code == 302


@pytest.mark.parametrize(
    "field,value",
    [("total", 1), ("customer_snapshot", {}), ("address_snapshot", {}), ("shipping_snapshot", {})],
)
def test_snapshot_guard(client, merchandise, field, value):
    from django.db import IntegrityError, transaction

    variant, city = merchandise
    user = customer(client)
    address = setup_customer(user, variant, city)
    order = create_order(user, address.pk, uuid.uuid4(), digest(review(user, address.pk)))
    with pytest.raises(IntegrityError), transaction.atomic():
        Order.objects.filter(pk=order.pk).update(**{field: value})
    with pytest.raises(IntegrityError), transaction.atomic():
        order.items.update(snapshot={})
    release(order.pk, user)
    order.refresh_from_db()
    assert order.fulfillment == "cancelled"


@pytest.mark.parametrize("point", ["item", "reservation", "history", "cart"])
def test_order_rollback(client, merchandise, monkeypatch, point):
    from django.db.models import QuerySet

    from apps.orders.models import OrderItem, OrderStatusHistory

    variant, city = merchandise
    user = customer(client)
    address = setup_customer(user, variant, city)
    expected = digest(review(user, address.pk))
    targets = {
        "item": OrderItem,
        "reservation": InventoryReservation,
        "history": OrderStatusHistory,
    }

    def fail(*args, **kwargs):
        raise RuntimeError("injected")

    if point == "cart":
        original = QuerySet.delete

        def delete(self):
            if self.model is CartItem:
                original(self)
                raise RuntimeError("injected")
            return original(self)

        monkeypatch.setattr(QuerySet, "delete", delete)
    else:
        monkeypatch.setattr(targets[point].objects, "create", fail)
    with pytest.raises(RuntimeError):
        create_order(user, address.pk, uuid.uuid4(), expected)
    assert not Order.objects.exists()
    assert not OrderItem.objects.exists()
    assert not InventoryReservation.objects.exists()
    assert CartItem.objects.count() == 1
    assert available(variant) == 1


@pytest.mark.django_db(transaction=True)
def test_concurrent_duplicate_confirmation(merchandise):
    from threading import Barrier

    variant, city = merchandise
    user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
    address = setup_customer(user, variant, city)
    token = uuid.uuid4()
    expected = digest(review(user, address.pk))
    barrier = Barrier(2)

    def run(_):
        close_old_connections()
        try:
            barrier.wait(timeout=5)
            return create_order(user, address.pk, token, expected).pk
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(run, range(2)))
    assert results[0] == results[1]
    assert Order.objects.count() == InventoryReservation.objects.count() == 1
    assert not CartItem.objects.exists()


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("override", [True, False])
def test_concurrent_shipping_change(merchandise, override):
    from threading import Event

    from django.db import transaction

    variant, city = merchandise
    user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
    address = setup_customer(user, variant, city)
    expected = digest(review(user, address.pk))
    started = Event()

    def confirm():
        close_old_connections()
        try:
            started.set()
            with pytest.raises(ShoppingError):
                create_order(user, address.pk, uuid.uuid4(), expected)
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=1) as pool:
        with transaction.atomic():
            if override:
                CityRate.objects.create(city=city, fee=40)
            else:
                ProvinceRate.objects.filter(province=city.province).update(fee=40)
            future = pool.submit(confirm)
            assert started.wait(5)
        future.result(timeout=10)
    assert not Order.objects.exists() and CartItem.objects.count() == 1


def test_order_ownership_and_csrf(client, merchandise):
    from django.test import Client

    from apps.accounts.session import CUSTOMER_BACKEND, SESSION_CONTEXT

    variant, city = merchandise
    user = customer(client)
    address = setup_customer(user, variant, city)
    order = create_order(user, address.pk, uuid.uuid4(), digest(review(user, address.pk)))
    other = User.objects.create_user(
        "09123456788", first_name="نام", last_name="نام", mobile_verified_at=timezone.now()
    )
    strict = Client(enforce_csrf_checks=True)
    strict.force_login(other, backend=CUSTOMER_BACKEND)
    session = strict.session
    session[SESSION_CONTEXT] = "customer"
    session.save()
    assert strict.get(reverse("orders:detail", args=[order.pk])).status_code == 404
    assert strict.get(reverse("orders:address_edit", args=[address.pk])).status_code == 404
    assert strict.post(reverse("orders:cancel", args=[order.pk])).status_code == 403
    with pytest.raises(ShoppingError):
        create_order(other, address.pk, order.token, order.quote_digest)
    assert Order.objects.count() == 1


@pytest.mark.django_db(transaction=True)
def test_concurrent_cancel_expire(merchandise, monkeypatch):
    from threading import Barrier

    variant, city = merchandise
    user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
    address = setup_customer(user, variant, city)
    order = create_order(user, address.pk, uuid.uuid4(), digest(review(user, address.pk)))
    future = order.expires_at + timedelta(seconds=1)
    monkeypatch.setattr(timezone, "now", lambda: future)
    barrier = Barrier(2)

    def run(expired):
        close_old_connections()
        try:
            barrier.wait(timeout=5)
            release(order.pk, None if expired else user, expired=expired)
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(run, [True, False]))
    assert order.history.count() == 2
    assert available(variant) == 1


def test_jalali_boundary():
    from datetime import UTC, datetime

    from apps.orders.dates import jalali_datetime

    assert jalali_datetime(datetime(2024, 3, 19, 20, 29, tzinfo=UTC)) == "۱۴۰۲/۱۲/۲۹ ۲۳:۵۹"
    assert jalali_datetime(datetime(2024, 3, 19, 20, 30, tzinfo=UTC)) == "۱۴۰۳/۰۱/۰۱ ۰۰:۰۰"


@pytest.mark.parametrize(
    "change", ["price", "quantity", "address", "threshold", "destination", "product"]
)
def test_quote_changes(client, merchandise, change):
    from apps.catalog.models import Product, Variant

    variant, city = merchandise
    user = customer(client)
    address = setup_customer(user, variant, city)
    expected = digest(review(user, address.pk))
    if change == "price":
        Variant.objects.filter(pk=variant.pk).update(price=150)
    elif change == "quantity":
        CartItem.objects.update(quantity=2)
    elif change == "address":
        Address.objects.filter(pk=address.pk).update(street="نشانی تازه")
    elif change == "threshold":
        ProvinceRate.objects.filter(province=city.province).update(free_threshold=300)
    elif change == "destination":
        City.objects.filter(pk=city.pk).update(is_active=False)
    else:
        Product.objects.filter(pk=variant.product_id).update(selling_enabled=False)
    with pytest.raises((ShoppingError, ShippingError)):
        create_order(user, address.pk, uuid.uuid4(), expected)
    assert not Order.objects.exists()
    assert CartItem.objects.count() == 1


def test_paid_lifecycle_and_history_delete(client, merchandise, settings):
    from django.db import IntegrityError, transaction

    from apps.orders.services import advance_fulfillment

    variant, city = merchandise
    user = customer(client)
    address = setup_customer(user, variant, city)
    order = create_order(user, address.pk, uuid.uuid4(), digest(review(user, address.pk)))
    staff = User.objects.create_superuser("09123456788", password="test-only-password")
    with pytest.raises(ShoppingError):
        advance_fulfillment(order.pk, staff, "confirmed")
    with pytest.raises(ShoppingError):
        advance_fulfillment(order.pk, user, "confirmed")
    with pytest.raises(IntegrityError), transaction.atomic():
        order.history.all().delete()
    from apps.payments.models import MockReceipt
    from apps.payments.services import initiate, verify

    settings.PAYMENT_MODE = "mock"
    attempt = initiate(order.pk, user)
    MockReceipt.objects.create(attempt=attempt, outcome="success")
    verify(attempt)
    Order.objects.filter(pk=order.pk).update(tracking="TEST-ONLY")
    for target in ("confirmed", "processing", "shipped", "delivered"):
        advance_fulfillment(order.pk, staff, target)
    assert order.history.count() == 6


@pytest.mark.django_db(transaction=True)
def test_concurrent_overlapping_orders(merchandise):
    from threading import Barrier

    variant, city = merchandise
    _, second = make_product(variant.product.primary_category, "second-order-ring", stock=1)
    inputs = []
    for index, mobile in enumerate(("09123456789", "09123456788")):
        user = User.objects.create_user(mobile, mobile_verified_at=timezone.now())
        first, last = (variant, second) if index == 0 else (second, variant)
        address = setup_customer(user, first, city)
        CartItem.objects.create(cart=Cart.objects.get(customer=user), variant=last, quantity=1)
        inputs.append((user, address.pk, uuid.uuid4(), digest(review(user, address.pk))))
    barrier = Barrier(2)

    def run(args):
        close_old_connections()
        try:
            barrier.wait(timeout=5)
            return create_order(*args).pk
        except ShoppingError:
            return None
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(run, inputs))
    assert sum(x is not None for x in results) == 1
    assert Order.objects.count() == 1 and InventoryReservation.objects.count() == 2
    assert CartItem.objects.count() == 2


@pytest.mark.django_db(transaction=True)
def test_concurrent_stock_reduction(merchandise):
    from threading import Barrier

    variant, city = merchandise
    user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
    address = setup_customer(user, variant, city)
    expected = digest(review(user, address.pk))
    barrier = Barrier(2)

    def run(kind):
        close_old_connections()
        try:
            barrier.wait(timeout=5)
            if kind == "order":
                create_order(user, address.pk, uuid.uuid4(), expected)
            else:
                adjust_stock(variant.pk, quantity=0)
            return True
        except (ShoppingError, ValidationError):
            return False
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(run, ["order", "stock"]))
    assert sum(results) == 1
    variant.refresh_from_db()
    assert variant.stock >= InventoryReservation.objects.count()


@pytest.mark.parametrize("change", ["discount", "expiry", "variant", "variation"])
def test_remaining_quote_changes(client, merchandise, change):
    from apps.catalog.models import Attribute, AttributeValue, Discount, Product, Variant
    from apps.catalog.services import save_variant, set_status

    variant, city = merchandise
    if change == "variation":
        attribute = Attribute.objects.create(name="رنگ")
        value = AttributeValue.objects.create(attribute=attribute, name="طلایی")
        product = Product.objects.create(
            primary_category=variant.product.primary_category,
            slug="variable",
            title="مدل",
            kind=Product.Kind.VARIABLE,
        )
        product.variation_attributes.add(attribute)
        from apps.catalog.models import ProductImage

        ProductImage.objects.create(product=product, file="catalog/test.webp", cover=True)
        variant = save_variant(Variant(product=product, price=100, stock=2), [value])
        set_status(product.pk, Product.Status.PUBLISHED)
    user = customer(client)
    address = setup_customer(user, variant, city)
    if change in ("discount", "expiry"):
        discount = Discount.objects.create(
            product=variant.product,
            kind="fixed",
            value=10,
            ends_at=timezone.now() + timedelta(hours=1),
        )
    expected = digest(review(user, address.pk))
    if change == "discount":
        Discount.objects.filter(pk=discount.pk).update(value=20)
    elif change == "expiry":
        Discount.objects.filter(pk=discount.pk).update(
            ends_at=timezone.now() - timedelta(seconds=1)
        )
    elif change == "variant":
        _, second = make_product(variant.product.primary_category, "replacement")
        CartItem.objects.update(variant=second)
    else:
        AttributeValue.objects.filter(pk=value.pk).update(name="نقره‌ای")
    with pytest.raises(ShoppingError):
        create_order(user, address.pk, uuid.uuid4(), expected)
    assert CartItem.objects.count() == 1 and not Order.objects.exists()
    assert not InventoryReservation.objects.exists()
    assert create_order(user, address.pk, uuid.uuid4(), digest(review(user, address.pk))).pk


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("change", ["delete", "disable", "remove_override", "city"])
def test_concurrent_shipping_removal(merchandise, change):
    from threading import Event

    from django.db import transaction

    variant, city = merchandise
    user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
    address = setup_customer(user, variant, city)
    if change == "remove_override":
        CityRate.objects.create(city=city, fee=40)
    expected = digest(review(user, address.pk))
    started = Event()

    def confirm():
        close_old_connections()
        try:
            started.set()
            with pytest.raises((ShippingError, ShoppingError)):
                create_order(user, address.pk, uuid.uuid4(), expected)
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=1) as pool:
        with transaction.atomic():
            if change == "delete":
                ProvinceRate.objects.filter(province=city.province).delete()
            elif change == "disable":
                ProvinceRate.objects.filter(province=city.province).update(enabled=False)
            elif change == "remove_override":
                CityRate.objects.filter(city=city).delete()
            else:
                City.objects.filter(pk=city.pk).update(is_active=False)
            future = pool.submit(confirm)
            assert started.wait(5)
        future.result(timeout=10)
    assert not Order.objects.exists() and not InventoryReservation.objects.exists()
    assert CartItem.objects.count() == 1


@pytest.mark.django_db(transaction=True)
def test_concurrent_multiple_quantities(merchandise):
    from threading import Barrier

    variant, city = merchandise
    adjust_stock(variant.pk, quantity=5)
    inputs = []
    for index in range(3):
        user = User.objects.create_user(f"0912345678{index}", mobile_verified_at=timezone.now())
        address = setup_customer(user, variant, city)
        CartItem.objects.filter(cart__customer=user).update(quantity=2)
        inputs.append((user, address.pk, uuid.uuid4(), digest(review(user, address.pk))))
    barrier = Barrier(3)

    def run(args):
        close_old_connections()
        try:
            barrier.wait(timeout=5)
            return create_order(*args).pk
        except ShoppingError:
            return None
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(run, inputs))
    assert sum(x is not None for x in results) == 2
    assert list(InventoryReservation.objects.values_list("quantity", flat=True)) == [2, 2]
    assert CartItem.objects.get().quantity == 2
    variant.refresh_from_db()
    assert available(variant) == 1


@pytest.mark.django_db(transaction=True)
def test_concurrent_expiration_repeated(merchandise, monkeypatch):
    from io import StringIO
    from threading import Barrier

    from django.core.management import call_command

    variant, city = merchandise
    user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
    address = setup_customer(user, variant, city)
    order = create_order(user, address.pk, uuid.uuid4(), digest(review(user, address.pk)))
    future = order.expires_at + timedelta(seconds=1)
    monkeypatch.setattr(timezone, "now", lambda: future)
    barrier = Barrier(2)

    def expire(_):
        close_old_connections()
        try:
            barrier.wait(timeout=5)
            call_command("expire_orders", stdout=StringIO())
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(expire, range(2)))
    assert order.history.count() == 2
    assert InventoryReservation.objects.get().state == "expired"
    assert available(variant) == 1


@pytest.mark.django_db(transaction=True)
def test_concurrent_cart_mutation_order(merchandise):
    from threading import Barrier
    from types import SimpleNamespace

    from apps.cart.services import mutate

    variant, city = merchandise
    adjust_stock(variant.pk, quantity=3)
    user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
    address = setup_customer(user, variant, city)
    expected = digest(review(user, address.pk))
    barrier = Barrier(2)

    def run(kind):
        close_old_connections()
        try:
            barrier.wait(timeout=5)
            if kind == "cart":
                mutate(SimpleNamespace(user=user), "add", variant.pk, 1, variant.product_id)
            else:
                create_order(user, address.pk, uuid.uuid4(), expected)
        except ShoppingError:
            assert kind == "order"
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(run, ["cart", "order"]))
    if Order.objects.exists():
        assert CartItem.objects.get().quantity == 1
        assert InventoryReservation.objects.get().quantity == 1
    else:
        assert CartItem.objects.get().quantity == 2
        assert not InventoryReservation.objects.exists()


@pytest.mark.parametrize(
    "point", ["order", "second_item", "second_reservation", "partial_cart", "boundary"]
)
def test_multiline_rollback_retry(client, merchandise, monkeypatch, point):
    from django.db.models import QuerySet

    from apps.cart.models import SavedItem
    from apps.orders.models import OrderItem, OrderStatusHistory
    from apps.wishlist.models import WishlistItem

    variant, city = merchandise
    _, second = make_product(variant.product.primary_category, "rollback-second")
    user = customer(client)
    address = setup_customer(user, variant, city)
    cart = Cart.objects.get(customer=user)
    CartItem.objects.create(cart=cart, variant=second, quantity=1)
    SavedItem.objects.create(customer=user, variant=second, quantity=1)
    WishlistItem.objects.create(customer=user, product=variant.product)
    expected = digest(review(user, address.pk))
    token = uuid.uuid4()
    model, count = {
        "order": (Order, 1),
        "second_item": (OrderItem, 2),
        "second_reservation": (InventoryReservation, 2),
        "boundary": (OrderStatusHistory, 1),
        "partial_cart": (None, 0),
    }[point]
    with monkeypatch.context() as patch:
        if model:
            original = model.objects.create
            calls = 0

            def fail(*args, **kwargs):
                nonlocal calls
                result = original(*args, **kwargs)
                calls += 1
                if calls == count:
                    raise RuntimeError("injected after write")
                return result

            patch.setattr(model.objects, "create", fail)
        else:
            original_delete = QuerySet.delete

            def partial(self):
                if self.model is CartItem:
                    original_delete(self.filter(pk=self.first().pk))
                    raise RuntimeError("partial conversion")
                return original_delete(self)

            patch.setattr(QuerySet, "delete", partial)
        with pytest.raises(RuntimeError):
            create_order(user, address.pk, token, expected)
    assert not Order.objects.exists() and not OrderItem.objects.exists()
    assert not InventoryReservation.objects.exists() and not OrderStatusHistory.objects.exists()
    assert CartItem.objects.count() == 2
    assert available(variant) == 1 and available(second) == 3
    assert SavedItem.objects.count() == WishlistItem.objects.count() == 1
    order = create_order(user, address.pk, token, expected)
    assert order.items.count() == 2 and InventoryReservation.objects.count() == 2
    assert not CartItem.objects.exists()
    assert SavedItem.objects.count() == WishlistItem.objects.count() == 1


@pytest.mark.django_db(transaction=True)
def test_history_migration_reverse_reapply(merchandise):
    from django.db import IntegrityError, transaction
    from django.db.migrations.executor import MigrationExecutor

    from apps.catalog.models import Variant

    variant, city = merchandise
    user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
    address = setup_customer(user, variant, city)
    order = create_order(user, address.pk, uuid.uuid4(), digest(review(user, address.pk)))

    def objects():
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT tgname, tgrelid::regclass::text FROM pg_trigger "
                "WHERE tgname = 'gj_history_guard'"
            )
            return set(cursor.fetchall())

    def catalog():
        queries = (
            "SELECT relkind::text, relname, '' FROM pg_class WHERE relnamespace = "
            "'public'::regnamespace AND relkind IN ('r','p','i','I')",
            "SELECT 'constraint', conname, pg_get_constraintdef(oid) FROM pg_constraint "
            "WHERE connamespace = 'public'::regnamespace",
            "SELECT 'function', oid::regprocedure::text, pg_get_functiondef(oid) FROM "
            "pg_proc WHERE pronamespace = 'public'::regnamespace AND prokind = 'f'",
            "SELECT 'trigger', tgrelid::regclass::text || '.' || tgname, "
            "pg_get_triggerdef(oid) FROM pg_trigger WHERE NOT tgisinternal AND tgrelid "
            "IN (SELECT oid FROM pg_class WHERE relnamespace = 'public'::regnamespace)",
        )
        with connection.cursor() as cursor:
            result = set()
            for query in queries:
                cursor.execute(query)
                result.update(cursor.fetchall())
            return result

    def function_exists():
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT to_regprocedure('public.gj_protect_order_history()') IS NOT NULL"
            )
            return cursor.fetchone()[0]

    before_catalog = catalog()
    assert function_exists()
    intended = {
        row
        for row in before_catalog
        if (
            row[0] == "function"
            and row[1]
            in {"gj_protect_order_history()", "gj_catalog_order_detachable(bigint,boolean)"}
        )
        or (
            row[0] == "constraint"
            and row[1]
            in {
                "orders_orderitem_historical_variant_id_check",
                "orders_inventoryreservation_historical_variant_id_check",
            }
        )
        or (row[0] == "trigger" and row[1].endswith(".gj_history_guard"))
    }
    assert len(intended) == 8
    before = objects()
    assert len(before) == 4
    with pytest.raises(IntegrityError), transaction.atomic():
        Order.objects.filter(pk=order.pk).update(customer_snapshot={})
    try:
        MigrationExecutor(connection).migrate([("orders", "0001_initial")])
        assert not objects()
        assert not function_exists()
        # Reversing orders also reverses the dependent commercial-review SQL
        # migration. Verify the exact restored Phase 3 function definition.
        from importlib import import_module

        previous_sql = import_module("apps.reviews.migrations.0006_test_payment_isolation").SQL
        prior_body = previous_sql.split("$$", 2)[1]
        current_function = next(
            row
            for row in before_catalog
            if row[:2] == ("function", "gj_invalidate_review_eligibility()")
        )
        header, _, footer = current_function[2].split("$function$", 2)
        restored_function = (
            *current_function[:2],
            f"{header}$function${prior_body}$function${footer}",
        )
        event_schema = {row for row in before_catalog if row[1].startswith("orders_operationalev")}
        assert ("r", "orders_operationalevent", "") in event_schema
        assert catalog() == (before_catalog - intended - event_schema - {current_function}) | {
            restored_function
        }
        assert Order.objects.filter(pk=order.pk).exists()
        assert Variant.objects.filter(pk=variant.pk).exists()
    finally:
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())
    assert objects() == before
    assert function_exists()
    assert catalog() == before_catalog
    with pytest.raises(IntegrityError), transaction.atomic():
        Order.objects.filter(pk=order.pk).update(customer_snapshot={})
    release(order.pk, user)
    assert Order.objects.get(pk=order.pk).fulfillment == "cancelled"


def test_checkout_progression_and_reconfirmation(client, merchandise):
    variant, city = merchandise
    profile = reverse("orders:start")
    review_url = reverse("orders:checkout", args=["review"])
    address_url = reverse("orders:checkout", args=["address"])
    assert client.get(reverse("orders:history")).status_code == 302
    assert client.get(reverse("orders:detail", args=[999])).status_code == 302
    assert client.post(review_url, {"token": str(uuid.uuid4())}).status_code == 302
    user = customer(client)
    assert client.get(review_url).url == reverse("orders:checkout", args=["profile"])
    assert client.post(profile, {"first_name": "", "last_name": "نام"}).status_code == 200
    address = setup_customer(user, variant, city)
    assert client.get(profile).context["form"].initial["first_name"] == user.first_name
    other = User.objects.create_user("09123456788", mobile_verified_at=timezone.now())
    foreign = Address.objects.create(
        owner=other,
        recipient="نام",
        mobile=other.mobile,
        city=city,
        postal_code="0123456789",
        street="نشانی",
    )
    assert client.post(address_url, {"address": foreign.pk}).status_code == 404
    client.post(address_url, {"address": address.pk})
    response = client.post(review_url, {"token": str(uuid.uuid4()), "total": 1})
    assert response.status_code == 200 and not Order.objects.exists()
    token = response.context["token"]
    ProvinceRate.objects.filter(province=city.province).update(fee=25)
    response = client.post(review_url, {"token": token})
    assert response.status_code == 200 and not Order.objects.exists()
    assert not InventoryReservation.objects.exists() and CartItem.objects.count() == 1
    assert response.context["token"] != token
    assert (
        client.post(review_url, {"token": response.context["token"], "total": 1}).status_code == 302
    )
    assert Order.objects.get().total == 125


def test_checkout_security_remaining(client, merchandise):
    from django.contrib import admin
    from django.test import Client, RequestFactory

    from apps.accounts.session import CUSTOMER_BACKEND, SESSION_CONTEXT
    from apps.orders.admin import OrderAdmin

    variant, city = merchandise
    user = customer(client)
    address = setup_customer(user, variant, city)
    Address.objects.filter(pk=address.pk).update(street="<script>alert(1)</script>")
    order = create_order(user, address.pk, uuid.uuid4(), digest(review(user, address.pk)))
    detail_url = reverse("orders:detail", args=[order.pk])
    response = client.get(detail_url)
    assert (
        "private" in response.headers["Cache-Control"]
        and "no-store" in response.headers["Cache-Control"]
    )
    assert b"&lt;script&gt;alert(1)&lt;/script&gt;" in response.content
    other = User.objects.create_user(
        "09123456788", mobile_verified_at=timezone.now(), is_staff=True
    )
    strict = Client(enforce_csrf_checks=True)
    strict.force_login(other, backend=CUSTOMER_BACKEND)
    session = strict.session
    session[SESSION_CONTEXT] = "customer"
    session.save()
    csrf = str(strict.get(reverse("orders:start")).context["csrf_token"])
    assert (
        strict.post(
            reverse("orders:cancel", args=[order.pk]), {"csrfmiddlewaretoken": csrf}
        ).status_code
        == 404
    )
    assert strict.post(reverse("orders:cancel", args=[order.pk])).status_code == 403
    assert (
        strict.post(
            reverse("orders:checkout", args=["review"]), {"token": str(order.token)}
        ).status_code
        == 403
    )
    request = RequestFactory().get("/admin/")
    request.user = other
    model_admin = OrderAdmin(Order, admin.site)
    assert not model_admin.has_view_permission(request)
    assert not model_admin.has_change_permission(request)
    assert not model_admin.get_actions(request)
    assert "payment" in model_admin.get_readonly_fields(request)
    assert Order.objects.get(pk=order.pk).fulfillment == "pending"


def test_cross_account_quote_and_bad_progression(client, merchandise):
    from apps.accounts.session import CUSTOMER_BACKEND, SESSION_CONTEXT

    variant, city = merchandise
    user = customer(client)
    address = setup_customer(user, variant, city)
    url = reverse("orders:checkout", args=["review"])
    client.post(reverse("orders:checkout", args=["address"]), {"address": address.pk})
    token = client.get(url).context["token"]
    stored = client.session["checkout_quote"]
    other = User.objects.create_user("09123456788", mobile_verified_at=timezone.now())
    other_address = setup_customer(other, variant, city)
    client.force_login(other, backend=CUSTOMER_BACKEND)
    session = client.session
    session[SESSION_CONTEXT] = "customer"
    session["checkout_address"] = other_address.pk
    session["checkout_quote"] = stored
    session.save()
    assert client.post(url, {"token": token, "digest": stored["digest"]}).status_code == 200
    assert not Order.objects.exists() and CartItem.objects.count() == 2
    session = client.session
    session["checkout_quote"].pop("digest")
    session.modified = True
    session.save()
    assert client.post(url, {"token": session["checkout_quote"]["token"]}).status_code == 200
    assert not Order.objects.exists()


@pytest.mark.django_db(transaction=True)
def test_concurrent_cross_account_token(merchandise):
    from threading import Barrier

    from django.test import Client

    from apps.accounts.session import CUSTOMER_BACKEND, SESSION_CONTEXT

    variant, city = merchandise
    adjust_stock(variant.pk, quantity=2)
    token = uuid.uuid4()
    inputs = []
    for mobile in ("09123456789", "09123456788"):
        user = User.objects.create_user(mobile, mobile_verified_at=timezone.now())
        address = setup_customer(user, variant, city)
        inputs.append((user, address.pk, token, digest(review(user, address.pk))))
    barrier = Barrier(2)

    def confirm(args):
        close_old_connections()
        try:
            barrier.wait(timeout=5)
            return create_order(*args).pk
        except ShoppingError as exc:
            assert str(exc) == "درخواست سفارش معتبر نیست."
            return None
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(confirm, inputs))
    assert sum(result is not None for result in results) == 1
    order = Order.objects.get(token=token)
    assert InventoryReservation.objects.count() == 1
    loser = next(args[0] for args in inputs if args[0].pk != order.customer_id)
    assert CartItem.objects.get(cart__customer=loser).quantity == 1
    assert not CartItem.objects.filter(cart__customer=order.customer).exists()
    client = Client()
    client.force_login(loser, backend=CUSTOMER_BACKEND)
    session = client.session
    session[SESSION_CONTEXT] = "customer"
    session.save()
    assert client.get(reverse("orders:detail", args=[order.pk])).status_code == 404
    assert (
        client.post(reverse("orders:checkout", args=["review"]), {"token": str(token)}).status_code
        == 302
    )
    assert Order.objects.count() == 1


def test_token_identity_validation_and_collision(client, merchandise):
    variant, city = merchandise
    adjust_stock(variant.pk, quantity=3)
    user = customer(client)
    address = setup_customer(user, variant, city)
    expected = digest(review(user, address.pk))
    with pytest.raises(ShoppingError):
        create_order(user, address.pk, "not-a-uuid", expected)
    first = uuid.uuid4()
    second = uuid.UUID(int=first.int ^ 1)
    assert first.bytes[:8] == second.bytes[:8]
    order = create_order(user, address.pk, first, expected)
    with pytest.raises(ShoppingError):
        create_order(user, address.pk, first, "different-digest")
    CartItem.objects.create(cart=Cart.objects.get(customer=user), variant=variant, quantity=1)
    other = create_order(user, address.pk, second, digest(review(user, address.pk)))
    assert order.pk != other.pk and Order.objects.count() == 2


@pytest.mark.parametrize(
    ("gregorian", "expected"),
    [
        ((2021, 3, 20), "۱۳۹۹/۱۲/۳۰"),
        ((2021, 3, 21), "۱۴۰۰/۰۱/۰۱"),
        ((2024, 3, 19), "۱۴۰۲/۱۲/۲۹"),
        ((2024, 3, 20), "۱۴۰۳/۰۱/۰۱"),
        ((2024, 4, 20), "۱۴۰۳/۰۲/۰۱"),
        ((2024, 9, 22), "۱۴۰۳/۰۷/۰۱"),
        ((2024, 10, 22), "۱۴۰۳/۰۸/۰۱"),
        ((2024, 2, 29), "۱۴۰۲/۱۲/۱۰"),
        ((2025, 3, 20), "۱۴۰۳/۱۲/۳۰"),
        ((2025, 3, 21), "۱۴۰۴/۰۱/۰۱"),
    ],
)
def test_jalali_reference_dates(gregorian, expected):
    from datetime import UTC, datetime

    from apps.orders.dates import jalali_datetime

    with timezone.override("UTC"):
        assert jalali_datetime(datetime(*gregorian, 12, tzinfo=UTC)).split()[0] == expected
    assert jalali_datetime(None) == "—"


def test_order_admin_presentation(client, merchandise):
    User.objects.create_superuser("09123456780", password="test-password")
    client.post(reverse("admin:login"), {"username": "09123456780", "password": "test-password"})
    admin_client = client
    variant, city = merchandise
    user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
    address = setup_customer(user, variant, city)
    order = create_order(user, address.pk, uuid.uuid4(), digest(review(user, address.pk)))
    from apps.orders.dates import jalali_datetime

    url = reverse("admin:orders_order_change", args=[order.pk])
    response = admin_client.get(url)
    assert response.status_code == 200
    for label in (
        "اطلاعات سفارش",
        "اطلاعات مشتری",
        "آدرس ارسال",
        "اقلام سفارش",
        "اطلاعات مالی",
        "رزرو موجودی",
        "وضعیت پرداخت و ارسال",
        "یادداشت‌های مدیریتی",
        "تاریخچه وضعیت سفارش",
        jalali_datetime(order.created_at),
        jalali_datetime(order.expires_at),
    ):
        assert label in response.content.decode()
    assert "payment" not in response.context["adminform"].form.fields
    assert "notes" in response.context["adminform"].form.fields
    listing = admin_client.get(reverse("admin:orders_order_changelist"), {"q": order.reference})
    assert list(listing.context["cl"].result_list) == [order]


def test_admin_permissions_and_inventory(client, merchandise, monkeypatch):
    from django.contrib import admin
    from django.contrib.auth.models import Permission
    from django.test import Client, RequestFactory
    from django.test.utils import CaptureQueriesContext

    from apps.catalog.models import Product, Variant
    from apps.orders.dates import jalali_datetime

    variant, city = merchandise
    user = customer(client)
    address = setup_customer(user, variant, city)
    order = create_order(user, address.pk, uuid.uuid4(), digest(review(user, address.pk)))
    date = jalali_datetime(order.created_at)
    assert date in client.get(reverse("orders:history")).content.decode()
    assert date in client.get(reverse("orders:detail", args=[order.pk])).content.decode()
    staff = User.objects.create_superuser("09123456780", password="test-password")
    admin_client = Client()
    admin_client.post(
        reverse("admin:login"), {"username": staff.mobile, "password": "test-password"}
    )
    url = reverse("admin:orders_order_change", args=[order.pk])
    listing = reverse("admin:orders_order_changelist")
    model_admin = admin.site._registry[Order]
    monkeypatch.setattr(model_admin, "list_per_page", 1)
    assert admin_client.get(listing, {"active_reservation": "yes"}).context["cl"].result_count == 1
    assert admin_client.get(listing, {"active_reservation": "no"}).context["cl"].result_count == 0
    assert admin_client.get(listing, {"q": user.mobile}).context["cl"].result_count == 1
    from apps.catalog.templatetags.storefront import fa_number, toman

    assert (
        admin_client.get(listing, {"q": fa_number(order.reference)}).context["cl"].result_count == 1
    )
    response = admin_client.get(url)
    html = response.content.decode()
    for value in (
        user.mobile,
        address.street,
        variant.sku,
        toman(order.total),
        jalali_datetime(order.history.first().created_at),
    ):
        assert value in html
    data = {
        "notes": "یادداشت آزمایشی",
        "tracking": "TEST",
        "payment": "paid",
        "total": 1,
        "_save": "1",
    }
    for inline in response.context["inline_admin_formsets"]:
        formset = inline.formset
        data.update(
            {
                f"{formset.prefix}-{key}": value
                for key, value in formset.management_form.initial.items()
            }
        )
        for form in formset.initial_forms:
            data[f"{form.prefix}-id"] = form.instance.pk
    assert admin_client.post(url, data).status_code == 302
    order.refresh_from_db()
    assert (order.notes, order.tracking, order.payment) == ("یادداشت آزمایشی", "TEST", "pending")
    actions = admin_client.get(listing).context["action_form"].fields["action"].choices
    assert {key for key, _ in actions} == {
        "",
        "cancel_pending",
        "confirm_paid",
        "process_paid",
        "ship_paid",
        "deliver_paid",
    }
    response = admin_client.post(
        listing, {"action": "confirm_paid", "_selected_action": order.pk}, follow=True
    )
    assert "تغییر وضعیت سفارش مجاز نیست." in response.content.decode()
    viewer = User.objects.create_user("09123456781", password="test-password", is_staff=True)
    viewer.user_permissions.add(
        *Permission.objects.filter(content_type__app_label="orders", codename__startswith="view_")
    )
    view_client = Client()
    view_client.post(
        reverse("admin:login"), {"username": viewer.mobile, "password": "test-password"}
    )
    assert view_client.get(url).status_code == 200
    assert not view_client.get(url).context["adminform"].form.fields
    assert view_client.post(url, data).status_code == 403
    assert view_client.get(listing).context["action_form"] is None
    request = RequestFactory().get("/")
    request.user = staff
    pa, va = admin.site._registry[Product], admin.site._registry[Variant]
    product = pa.get_queryset(request).get(pk=variant.product_id)
    row = va.get_queryset(request).get(pk=variant.pk)
    with CaptureQueriesContext(connection) as queries:
        assert "رزرو فعال: 1" in pa.inventory(product)
        assert (va.physical_units(row), va.reserved_units(row), va.available_units(row)) == (
            1,
            1,
            0,
        )
    assert len(queries) == 0
    assert (
        admin_client.get(reverse("admin:catalog_product_changelist"), {"product_stock": "out"})
        .context["cl"]
        .result_count
        == 1
    )
    assert (
        admin_client.get(reverse("admin:catalog_variant_changelist"), {"stock_status": "out"})
        .context["cl"]
        .result_count
        == 1
    )
    with pytest.raises((ValidationError, ShoppingError)):
        adjust_stock(variant.pk, quantity=0)
    release(order.pk, user)
    assert va.available_units(va.get_queryset(request).get(pk=variant.pk)) == 1


@pytest.mark.django_db(transaction=True)
def test_fingerprint_readonly_and_media(monkeypatch, settings, tmp_path):
    from django.core.files.storage import default_storage
    from django.db import DatabaseError

    from scripts.verification.fingerprint import fingerprint

    settings.MEDIA_ROOT = tmp_path
    product, _ = make_product(
        Category.objects.create(name="آزمایشی", slug="fingerprint"), "fingerprint"
    )
    product.demo_key = "verification-fixture"
    product.save(update_fields=["demo_key"])
    path = tmp_path / "catalog/test.webp"
    path.parent.mkdir()
    path.write_bytes(b"fixture")
    first = fingerprint()
    assert first == fingerprint()
    assert first["demo_products"] == 1
    assert first["missing_media"] == 0
    assert len(first["groups"]) == 24
    assert "catalog.CommercialChange" in first["groups"]
    assert "catalog.DepartmentPresentation" in first["groups"]
    assert all(len(group["sha256"]) == 64 for group in first["groups"].values())
    path.write_bytes(b"changed")
    assert fingerprint()["media_sha256"] != first["media_sha256"]
    path.unlink()
    assert fingerprint()["missing_media"] == 1

    original = default_storage.exists

    def attempt_write(name):
        Category.objects.create(name="Forbidden", slug="forbidden")
        return original(name)

    monkeypatch.setattr(default_storage, "exists", attempt_write)
    with pytest.raises(DatabaseError, match="read-only"):
        fingerprint()
    assert not Category.objects.filter(slug="forbidden").exists()


def test_admin_order_pagination(client, merchandise, monkeypatch):
    from django.contrib import admin
    from django.contrib.auth.models import Permission

    variant, city = merchandise
    adjust_stock(variant.pk, quantity=6)
    user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
    address = setup_customer(user, variant, city)
    orders = []
    for i in range(6):
        if i:
            CartItem.objects.create(
                cart=Cart.objects.get(customer=user), variant=variant, quantity=1
            )
        orders.append(
            create_order(user, address.pk, uuid.uuid4(), digest(review(user, address.pk)))
        )
    release(orders[0].pk, user)
    staff = User.objects.create_user("09123456780", password="test-password", is_staff=True)
    staff.user_permissions.add(Permission.objects.get(codename="view_order"))
    url = reverse("admin:orders_order_changelist")
    assert client.get(url).status_code == 302
    client.post(reverse("admin:login"), {"username": staff.mobile, "password": "test-password"})
    monkeypatch.setattr(admin.site._registry[Order], "list_per_page", 2)

    def pages(params, expected):
        actual = []
        for page in range(1, (len(expected) + 1) // 2 + 1):
            response = client.get(url, {**params, "p": page})
            assert response.status_code == 200
            assert 'class="paginator"' in response.content.decode()
            if page == 1:
                assert "p=2" in response.content.decode()
            assert response.context["action_form"] is None
            actual.extend(row.pk for row in response.context["cl"].result_list)
        assert actual == [row.pk for row in expected]

    pages({}, orders[::-1])
    pages({"q": user.mobile}, orders[::-1])
    pages({"q": user.mobile, "active_reservation": "yes"}, orders[:0:-1])
    assert (
        client.post(reverse("admin:orders_order_change", args=[orders[0].pk]), {}).status_code
        == 403
    )


def test_admin_expired_reservation_rendering(client, merchandise, monkeypatch):
    from apps.orders.dates import jalali_datetime

    variant, city = merchandise
    user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
    address = setup_customer(user, variant, city)
    order = create_order(user, address.pk, uuid.uuid4(), digest(review(user, address.pk)))
    staff = User.objects.create_superuser("09123456780", password="test-password")
    client.post(reverse("admin:login"), {"username": staff.mobile, "password": "test-password"})
    product_url = reverse("admin:catalog_product_changelist")
    variant_url = reverse("admin:catalog_variant_changelist")
    order_url = reverse("admin:orders_order_changelist")
    detail_url = reverse("admin:orders_order_change", args=[order.pk])

    def quantities(reserved, purchasable):
        product = client.get(product_url).content.decode()
        assert (
            f"موجودی فیزیکی: 1 | رزرو فعال: {reserved} | موجودی قابل خرید: {purchasable}" in product
        )
        row = client.get(variant_url).context["cl"].result_list[0]
        assert (row.stock, row.reserved_count, available(row)) == (1, reserved, purchasable)
        assert client.get(variant_url, {"stock_status": "out"}).context["cl"].result_count == int(
            not purchasable
        )
        assert (
            client.get(order_url, {"active_reservation": "yes"}).context["cl"].result_count
            == reserved
        )

    quantities(1, 0)
    expired_now = order.expires_at + timedelta(seconds=1)
    monkeypatch.setattr(timezone, "now", lambda: expired_now)
    quantities(0, 1)
    reservation = InventoryReservation.objects.get(item__order=order)
    assert reservation.state == "active"
    html = client.get(detail_url).content.decode()
    assert jalali_datetime(reservation.expires_at) in html
    assert "منقضی شده" in html
    assert "فعال —" not in html
    assert client.get(order_url, {"active_reservation": "no"}).context["cl"].result_count == 1
    release(order.pk, user)
    quantities(0, 1)


def test_jalali_full_range_against_icu():
    import json
    import shutil
    import subprocess
    from datetime import UTC, datetime, timedelta

    from apps.orders.dates import jalali_datetime

    node = shutil.which("node")
    if not node:
        pytest.skip("Node ICU Persian calendar reference unavailable")
    script = """
    const formatter = new Intl.DateTimeFormat('en-u-ca-persian', {
        timeZone: 'Asia/Tehran', year: 'numeric', month: 'numeric', day: 'numeric'
    });
    if (formatter.resolvedOptions().calendar !== 'persian') process.exit(1);
    const result = [];
    for (let t = Date.UTC(2000, 0, 1, 12); t <= Date.UTC(2100, 11, 31, 12); t += 86400000) {
        const parts = formatter.formatToParts(new Date(t));
        const p = Object.fromEntries(parts.map(x => [x.type,x.value]));
        result.push([p.year, p.month.padStart(2,'0'), p.day.padStart(2,'0')].join('/'));
    }
    console.log(JSON.stringify(result));
    """
    reference = json.loads(subprocess.check_output([node, "-e", script], text=True))
    assert len(reference) == 36890
    start = datetime(2000, 1, 1, 12, tzinfo=UTC)
    digits = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
    with timezone.override("UTC"):
        for offset, expected in enumerate(reference):
            day = start + timedelta(days=offset)
            assert jalali_datetime(day).split()[0].translate(digits) == expected, day


def test_checkout_review_navigation_recovers_committed_order(client, merchandise):
    from apps.accounts.session import CUSTOMER_BACKEND, SESSION_CONTEXT

    variant, city = merchandise
    user = customer(client)
    address = setup_customer(user, variant, city)
    url = reverse("orders:checkout", args=["review"])
    client.post(reverse("orders:checkout", args=["address"]), {"address": address.pk})
    first = client.get(url)
    assert first.status_code == 200
    assert "اگر پاسخ ثبت سفارش دریافت نشد" in first.content.decode()
    # No submitted request: a revisit must still offer a valid review.
    retry = client.get(url)
    assert retry.status_code == 200 and not Order.objects.exists()
    token = retry.context["token"]
    destination = client.post(url, {"token": token}).url
    stored = client.session["checkout_quote"]
    assert client.get(url).url == destination
    assert client.get(url).url == destination
    assert Order.objects.count() == InventoryReservation.objects.count() == 1
    assert not CartItem.objects.exists()
    order = Order.objects.get()
    assert order.history.count() == 1
    other = User.objects.create_user("09123456788", mobile_verified_at=timezone.now())
    client.force_login(other, backend=CUSTOMER_BACKEND)
    session = client.session
    session[SESSION_CONTEXT] = "customer"
    session["checkout_quote"] = stored
    session.save()
    assert client.get(url).url != destination
    assert client.get(destination).status_code == 404
    assert Order.objects.count() == 1


def test_checkout_invalid_form_accessibility(client, merchandise):
    variant, city = merchandise
    user = customer(client)
    address = setup_customer(user, variant, city)
    profile = client.post(reverse("orders:start"), {"first_name": "", "last_name": "نام"})
    assert profile.status_code == 200
    html = profile.content.decode()
    assert "data-checkout-invalid" in html
    assert 'aria-invalid="true"' in html
    assert 'aria-describedby="id_first_name_error"' in html
    assert 'id="id_first_name_error"' in html
    url = reverse("orders:address_edit", args=[address.pk])
    response = client.post(
        url,
        {
            "recipient": "گیرنده",
            "mobile": user.mobile,
            "province": city.province_id,
            "city": city.pk,
            "postal_code": "123",
            "street": "نشانی آزمایشی",
        },
    )
    assert response.status_code == 200
    html = response.content.decode()
    assert "data-checkout-invalid" in html
    assert 'aria-describedby="id_postal_code_helptext id_postal_code_error"' in html
    assert 'id="id_postal_code_error"' in html
    assert "کد پستی باید ده رقم باشد" in html
    assert "نشانی آزمایشی" in html


def test_checkout_stepper_reuses_profile_and_selected_address(client, merchandise):
    variant, city = merchandise
    user = customer(client)
    address = setup_customer(user, variant, city)
    start = reverse("orders:start")
    response = client.get(start)
    assert response.context["reuse_profile"]
    assert b'aria-current="step"' in response.content
    assert b'name="first_name"' not in response.content
    assert b'name="reuse_profile"' in response.content
    assert client.get(start + "?edit=1").context["reuse_profile"] is False
    assert client.post(start, {"reuse_profile": "1"}).url == reverse(
        "orders:checkout", args=["address"]
    )
    address_url = reverse("orders:checkout", args=["address"])
    client.post(address_url, {"address": address.pk})
    assert client.get(address_url).context["selected_address"] == address.pk
    review_url = reverse("orders:checkout", args=["review"])
    response = client.get(review_url)
    assert response.context["quote"]["shipping"]["fee"] == 20
    assert b"checkout-step is-current" in response.content
    response = client.post(review_url, {"token": response.context["token"]}, follow=True)
    assert b'aria-current="step"' in response.content
    assert Order.objects.get().payment == "pending"
    assert response.context["order"].fulfillment == "pending"


def test_admin_rate_and_reservation_labels(client, merchandise):
    from django.contrib import admin
    from django.contrib.auth.models import Permission
    from django.test import RequestFactory

    from apps.catalog.models import Product
    from apps.catalog.templatetags.storefront import fa_number
    from apps.orders.dates import jalali_datetime
    from apps.orders.models import OrderItem

    variant, city = merchandise
    province_rate = ProvinceRate.objects.get(province=city.province)
    city_rate = CityRate.objects.create(city=city, fee=10)
    user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
    address = setup_customer(user, variant, city)
    order = create_order(user, address.pk, uuid.uuid4(), digest(review(user, address.pk)))
    item = order.items.get()
    reservation = item.reservation
    title = item.snapshot["title"]
    Product.objects.filter(pk=variant.product_id).update(title="عنوان جدید")
    assert str(province_rate) == city.province.name
    assert str(city_rate) == f"{city.name} — {city.province.name}"
    assert str(item) == str(reservation) == f"{title} — {order.reference}"
    sample = OrderItem(order=order, snapshot={"title": title, "values": [["رنگ", "سبز"]]})
    assert str(sample) == f"{title} — رنگ: سبز — {order.reference}"

    staff = User.objects.create_superuser("09123456780", password="test-password")
    client.post(reverse("admin:login"), {"username": staff.mobile, "password": "test-password"})
    cases = [
        ("shipping_provincerate", province_rate, "استان", str(province_rate)),
        ("shipping_cityrate", city_rate, "شهر", str(city_rate)),
        ("orders_inventoryreservation", reservation, "کالای رزروشده", fa_number(str(reservation))),
    ]
    for name, record, heading, label in cases:
        response = client.get(reverse(f"admin:{name}_changelist"))
        assert response.status_code == 200
        html = response.content.decode()
        assert heading in html
        assert label in html
        assert reverse(f"admin:{name}_change", args=[record.pk]) in html
        for unwanted in ("ProvinceRate object", "CityRate object", "OrderItem object"):
            assert unwanted not in html
        detail = client.get(reverse(f"admin:{name}_change", args=[record.pk]))
        assert detail.status_code == 200
        assert str(record) in detail.content.decode()
    assert jalali_datetime(reservation.expires_at) in html
    assert "فعال" in html
    assert "عنوان جدید" not in html

    viewer = User.objects.create_user("09123456781", is_staff=True)
    viewer.user_permissions.add(Permission.objects.get(codename="view_inventoryreservation"))
    request = RequestFactory().get("/")
    request.user = viewer
    model_admin = admin.site._registry[InventoryReservation]
    assert model_admin.has_view_permission(request, reservation)
    assert not model_admin.has_change_permission(request, reservation)
    assert not model_admin.has_add_permission(request)
    assert not model_admin.has_delete_permission(request, reservation)


def test_history_search_filters_and_payment_eligibility(client, merchandise, settings):
    from apps.catalog.templatetags.storefront import fa_number
    from apps.payments.services import initiate

    settings.PAYMENT_MODE = "mock"
    variant, city = merchandise
    user = customer(client)
    address = setup_customer(user, variant, city)
    order = create_order(user, address.pk, uuid.uuid4(), digest(review(user, address.pk)))
    url = reverse("orders:history")
    response = client.get(url, {"q": fa_number(order.reference), "payment": "pending"})
    assert list(response.context["page"]) == [order]
    assert response.context["page"][0].units == 1
    assert response.context["page"][0].can_continue
    assert not order.payments.exists()
    initiate(order.pk, user)
    assert not client.get(url).context["page"][0].can_continue
    assert not client.get(url, {"payment": "paid"}).context["page"].object_list
    assert not client.get(url, {"q": "999999"}).context["page"].object_list


def test_checkout_navigation_eligibility(client, merchandise):
    variant, city = merchandise
    user = customer(client)
    address = setup_customer(user, variant, city)
    profile = reverse("orders:start")
    review_url = reverse("orders:checkout", args=["review"])
    address_url = reverse("orders:checkout", args=["address"])
    assert not client.get(profile).context["review_ready"]
    assert client.get(review_url).url == address_url
    client.post(address_url, {"address": address.pk})
    assert client.get(profile).context["review_ready"]
    assert client.get(address_url).context["selected_address"] == address.pk
    quote = client.get(review_url)
    assert quote.context["token"]
    assert not Order.objects.exists()
    assert client.post(review_url, {"token": quote.context["token"]}).status_code == 302
    order = Order.objects.get()
    assert client.get(review_url).url == reverse("orders:detail", args=[order.pk])
    assert not order.payments.exists()


@pytest.mark.parametrize("language", ["fa", "en"])
def test_shipping_destination_rules_and_localization(merchandise, language):
    from django.utils.translation import gettext, override

    _, city = merchandise
    with override(language):
        rate = ProvinceRate.objects.get(province=city.province)
        city_rate = CityRate.objects.create(city=city, fee=7, free_threshold=None)
        assert quote(city.pk, 200)["fee"] == 7
        assert quote(city.pk, 200)["rate_type"] == "cityrate"
        city_rate.delete()
        assert quote(city.pk, 201)["fee"] == 0
        rate.delete()
        with pytest.raises(ShippingError) as error:
            quote(city.pk, 200)
        assert str(error.value) == gettext("Shipping to this destination is currently unavailable.")
        ProvinceRate.objects.create(province=city.province, fee=7, free_threshold=0)
        assert quote(city.pk, 0)["fee"] == 0
        City.objects.filter(pk=city.pk).update(is_active=False)
        with pytest.raises(ShippingError) as error:
            quote(city.pk, 200)
        assert str(error.value) == gettext("The shipping destination is invalid.")
        City.objects.filter(pk=city.pk).update(is_active=True)
        Province.objects.filter(pk=city.province_id).update(is_active=False)
        with pytest.raises(ShippingError):
            quote(city.pk, 200)


@pytest.mark.parametrize("free", [False, True])
def test_discounted_shipping_threshold_and_frozen_payment(client, merchandise, settings, free):
    from apps.catalog.models import Discount
    from apps.payments.models import MockReceipt
    from apps.payments.services import initiate, verify
    from apps.payments.zarinpal import ProductionAdapter

    settings.PAYMENT_MODE = "mock"
    variant, city = merchandise
    user = customer(client)
    address = setup_customer(user, variant, city)
    Discount.objects.create(product=variant.product, kind="fixed", value=20)
    rate = ProvinceRate.objects.get(province=city.province)
    rate.free_threshold = 80 if free else 81
    rate.save()
    client.post(reverse("orders:checkout", args=["address"]), {"address": address.pk})
    url = reverse("orders:checkout", args=["review"])
    response = client.get(url)
    expected_fee = 0 if free else 20
    assert response.context["quote"]["shipping"]["fee"] == expected_fee
    response = client.post(
        url, {"token": response.context["token"], "shipping_fee": 9999, "total": 1}
    )
    assert response.status_code == 302
    order = Order.objects.get()
    assert (order.subtotal, order.discount, order.shipping_fee, order.total) == (
        100,
        20,
        expected_fee,
        80 + expected_fee,
    )
    snapshot = order.shipping_snapshot.copy()
    rate.fee = 901
    rate.free_threshold = None
    rate.save()
    attempt = initiate(order.pk, user)
    assert attempt.amount == order.total
    assert (
        ProductionAdapter(
            "11111111-1111-1111-1111-111111111111", "https://example.test/payments/callback/", None
        ).amount(attempt)
        == order.total * 10
    )
    MockReceipt.objects.create(attempt=attempt, outcome="failed")
    assert verify(attempt).state == "failed"
    retry = initiate(order.pk, user)
    assert retry.amount == attempt.amount
    order.refresh_from_db()
    assert order.shipping_snapshot == snapshot and order.shipping_fee == expected_fee


def test_shipping_admin_rule_guidance_and_validation(merchandise):
    from django.contrib import admin
    from django.test import RequestFactory
    from django.utils.translation import override

    _, city = merchandise
    request = RequestFactory().get("/")
    request.user = User.objects.create_superuser("09123456780", password="fixture-password")
    with override("fa"):
        form_class = admin.site._registry[CityRate].get_form(request)
        form = form_class(data={"city": city.pk, "enabled": "on", "fee": -1, "free_threshold": -1})
        assert not form.is_valid() and {"fee", "free_threshold"} <= form.errors.keys()
        assert "تعرفه شهر" in str(form.fields["enabled"].help_text)
        assert "پس از تخفیف" in str(form.fields["free_threshold"].help_text)
        form = form_class(data={"city": city.pk, "enabled": "on", "fee": 0, "free_threshold": ""})
        assert form.is_valid(), form.errors


def test_reserved_product_readiness(client, merchandise):
    from apps.catalog.models import Product, ProductImage, Variant
    from apps.catalog.readiness import assess_product

    variant, city = merchandise
    user = customer(client)
    address = setup_customer(user, variant, city)
    create_order(user, address.pk, uuid.uuid4(), digest(review(user, address.pk)))

    def snapshot():
        return [
            list(model.objects.order_by("pk").values())
            for model in (Product, Variant, ProductImage, InventoryReservation)
        ]

    before = snapshot()
    result = assess_product(variant.product_id, show_inventory=True)
    assert result["product"].status == "published"
    assert result["physical"] == result["reserved"] == 1
    assert result["units"] == 0 and result["warnings"] and not result["blockers"]
    assert before == snapshot()
