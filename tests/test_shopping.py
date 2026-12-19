import pytest
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.accounts.session import CUSTOMER_BACKEND, SESSION_CONTEXT
from apps.cart.models import Cart, CartItem, SavedItem
from apps.cart.services import KEY, merge
from apps.catalog.models import Category
from apps.wishlist.models import WishlistItem
from tests.test_storefront import make_product

pytestmark = pytest.mark.django_db


@pytest.fixture
def merchandise():
    return make_product(Category.objects.create(name="حلقه", slug="rings"), "sample", stock=5)


def customer(client):
    user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
    client.force_login(user, backend=CUSTOMER_BACKEND)
    session = client.session
    session[SESSION_CONTEXT] = "customer"
    session.save()
    return user


def act(client, action, **data):
    return client.post(reverse("cart:action", args=[action]), data)


def test_guest_cart_limits_and_totals(client, merchandise):
    p, v = merchandise
    assert act(client, "add", product=p.pk, variant=v.pk, quantity="۲").status_code == 302
    assert act(client, "add", product=p.pk, variant=v.pk, quantity=4).status_code == 302
    result = client.get(reverse("cart:page"))
    assert result.context["units"] == 2
    assert result.context["total"] == 200
    assert not Cart.objects.exists()
    assert client.get(reverse("cart:action", args=["clear"])).status_code == 405
    act(client, "update", variant=v.pk, quantity=1)
    assert client.get(reverse("cart:page")).context["units"] == 1
    v.refresh_from_db()
    assert v.stock == 5


def test_persistent_saved_and_wishlist(client, merchandise):
    p, v = merchandise
    user = customer(client)
    act(client, "add", product=p.pk, variant=v.pk, quantity=2)
    act(client, "save", variant=v.pk)
    assert SavedItem.objects.get(customer=user).quantity == 2
    assert not CartItem.objects.exists()
    act(client, "restore", variant=v.pk)
    assert CartItem.objects.get(cart__customer=user).quantity == 2
    assert not SavedItem.objects.exists()
    client.post(
        reverse("wishlist:action"), {"product": p.pk, "action": "add", "next": "/wishlist/"}
    )
    assert WishlistItem.objects.filter(customer=user, product=p).exists()
    assert client.get(reverse("wishlist:page")).status_code == 200


def test_merge_idempotent(client, merchandise):
    p, v = merchandise
    act(client, "add", product=p.pk, variant=v.pk, quantity=2)
    session = client.session
    assert KEY in session
    user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
    merge(user, session)
    merge(user, session)
    assert CartItem.objects.get(cart__customer=user).quantity == 2


def test_hidden_cart_item_retained(client, merchandise):
    p, v = merchandise
    act(client, "add", product=p.pk, variant=v.pk, quantity=1)
    p.status = "archived"
    p.save(update_fields=["status"])
    result = client.get(reverse("cart:page"))
    assert result.context["units"] == 1
    assert result.context["total"] == 0
    assert result.context["rows"][0]["title"] == "کالای ناموجود"


def test_merge_rollback_and_retry(client, merchandise, monkeypatch):
    from django.db import DatabaseError

    from apps.cart.models import MergeReceipt
    from apps.cart.services import MERGE_OWNER

    p, v = merchandise
    act(client, "add", product=p.pk, variant=v.pk, quantity=2)
    raw = client.session[KEY]
    user = customer(client)
    session = client.session
    session[KEY] = raw
    session[MERGE_OWNER] = user.pk
    session.save()
    with monkeypatch.context() as patch:

        def fail(*args, **kwargs):
            raise DatabaseError("test failure")

        patch.setattr(CartItem.objects, "update_or_create", fail)
        act(client, "retry-merge")
    assert not MergeReceipt.objects.exists()
    assert not CartItem.objects.exists()
    assert client.session[KEY] == raw
    act(client, "retry-merge")
    assert CartItem.objects.get(cart__customer=user).quantity == 2
    assert KEY not in client.session


def test_failed_restore_and_protected_catalog(client, merchandise):
    from django.core.exceptions import ValidationError

    from apps.catalog.services import delete_catalog_product

    p, v = merchandise
    user = customer(client)
    act(client, "add", product=p.pk, variant=v.pk, quantity=2)
    act(client, "save", variant=v.pk)
    v.stock = 1
    v.save(update_fields=["stock"])
    act(client, "restore", variant=v.pk)
    assert SavedItem.objects.get(customer=user).quantity == 2
    assert not CartItem.objects.exists()
    with pytest.raises(ValidationError):
        delete_catalog_product(p.pk)


@pytest.mark.parametrize("quantity", ["0", "-1", "1.5", "abc", "999999999999999999999"])
def test_invalid_quantities(client, merchandise, quantity):
    p, v = merchandise
    act(client, "add", product=p.pk, variant=v.pk, quantity=quantity)
    assert client.get(reverse("cart:page")).context["units"] == 0


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("initial, additions, expected", [(0, 2, 2), (4, 2, 5)])
def test_concurrent_cart_additions(merchandise, initial, additions, expected):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from types import SimpleNamespace

    from django.db import connections

    from apps.cart.services import ShoppingError, mutate

    p, v = merchandise
    user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
    request = SimpleNamespace(user=user)
    if initial:
        mutate(request, "add", v.pk, initial, p.pk)
    barrier = Barrier(additions)

    def worker():
        try:
            barrier.wait(timeout=5)
            mutate(request, "add", v.pk, 1, p.pk)
        except ShoppingError:
            return False
        finally:
            connections.close_all()
        return True

    with ThreadPoolExecutor(max_workers=additions) as pool:
        results = list(pool.map(lambda _: worker(), range(additions)))
    assert sum(results) == expected - initial
    assert Cart.objects.filter(customer=user).count() == 1
    assert CartItem.objects.get(cart__customer=user).quantity == expected


def test_csrf_and_cross_session(client, merchandise):
    from django.test import Client

    p, v = merchandise
    strict = Client(enforce_csrf_checks=True)
    assert act(strict, "add", product=p.pk, variant=v.pk, quantity=1).status_code == 403
    act(client, "add", product=p.pk, variant=v.pk, quantity=2, price=1)
    assert client.get(reverse("cart:page")).context["total"] == 200
    assert Client().get(reverse("cart:page")).context["units"] == 0
    assert client.get(reverse("wishlist:action")).status_code == 405


def test_merge_receipt_cannot_cross_customer(client, merchandise):
    from apps.cart.services import ShoppingError

    p, v = merchandise
    act(client, "add", product=p.pk, variant=v.pk, quantity=2)
    session = client.session
    first = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
    second = User.objects.create_user("09123456788", mobile_verified_at=timezone.now())
    merge(first, session)
    with pytest.raises(ShoppingError):
        merge(second, session)
    assert not Cart.objects.filter(customer=second).exists()


def test_cart_get_does_not_change_stock_or_quantity(client, merchandise):
    p, v = merchandise
    user = customer(client)
    act(client, "add", product=p.pk, variant=v.pk, quantity=3)
    v.stock = 1
    v.save(update_fields=["stock"])
    result = client.get(reverse("cart:page"))
    assert result.context["invalid"]
    assert result.context["total"] == 0
    assert CartItem.objects.get(cart__customer=user).quantity == 3
    assert "no-store" in result.headers["Cache-Control"]


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize(
    "scenario",
    [
        "update",
        "remove",
        "clear",
        "merge",
        "favorite",
        "favorite_remove",
        "save",
        "restore",
        "move",
    ],
)
def test_concurrent_shopping_operations(merchandise, scenario):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from types import SimpleNamespace

    from django.db import connections

    from apps.cart.models import MergeReceipt
    from apps.cart.services import ShoppingError, mutate, save_guest, saved_mutation
    from apps.wishlist.views import change

    p, v = merchandise
    user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
    request = SimpleNamespace(user=user)
    session = {}
    save_guest(session, {v.pk: 2})
    if scenario in {"update", "remove", "clear", "save", "move"}:
        mutate(request, "add", v.pk, 1, p.pk)
    if scenario in {"restore", "move"}:
        SavedItem.objects.create(customer=user, variant=v, quantity=1)
    operations = {
        "update": [
            lambda: mutate(request, "update", v.pk, 2),
            lambda: mutate(request, "update", v.pk, 3),
        ],
        "remove": [
            lambda: mutate(request, "remove", v.pk),
            lambda: mutate(request, "update", v.pk, 2),
        ],
        "clear": [lambda: mutate(request, "clear"), lambda: mutate(request, "add", v.pk, 1, p.pk)],
        "merge": [lambda: merge(user, session)] * 2,
        "favorite": [lambda: change(user, p.pk)] * 2,
        "favorite_remove": [lambda: change(user, p.pk), lambda: change(user, p.pk, True)],
        "save": [lambda: saved_mutation(request, "save", v.pk)] * 2,
        "restore": [lambda: saved_mutation(request, "restore", v.pk)] * 2,
        "move": [
            lambda: saved_mutation(request, "save", v.pk),
            lambda: saved_mutation(request, "restore", v.pk),
        ],
    }[scenario]
    barrier = Barrier(2)

    def worker(operation):
        try:
            barrier.wait(timeout=5)
            operation()
        except ShoppingError:
            pass
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(worker, operations))
    cart = list(CartItem.objects.filter(cart__customer=user).values_list("quantity", flat=True))
    saved = list(SavedItem.objects.filter(customer=user).values_list("quantity", flat=True))
    assert Cart.objects.filter(customer=user).count() <= 1
    assert len(cart) <= 1 and len(saved) <= 1
    assert all(1 <= n <= 5 for n in cart + saved)
    if scenario == "update":
        assert cart in ([2], [3])
    elif scenario == "remove":
        assert cart == []
    elif scenario == "clear":
        assert cart in ([], [1])
    elif scenario == "merge":
        assert cart == [2] and MergeReceipt.objects.count() == 1
    elif scenario == "favorite":
        assert WishlistItem.objects.filter(customer=user, product=p).count() == 1
    elif scenario == "save":
        assert cart == [] and saved == [1]
    elif scenario == "restore":
        assert cart == [1] and saved == []
    elif scenario == "move":
        assert sum(cart + saved) == 2
    v.refresh_from_db()
    assert v.stock == 5


@pytest.mark.parametrize("existing", [False, True])
def test_otp_guest_merge_and_favorite(client, merchandise, monkeypatch, settings, existing):
    from apps.notifications import sms

    settings.DEBUG = True
    settings.OTP_CONSOLE_SMS = True
    codes = []
    monkeypatch.setattr(sms, "send_otp", lambda mobile, code: codes.append(code))
    p, v = merchandise
    if existing:
        user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
        cart = Cart.objects.create(customer=user)
        CartItem.objects.create(cart=cart, variant=v, quantity=4)
    act(client, "add", product=p.pk, variant=v.pk, quantity=2)
    response = client.post(
        reverse("wishlist:action"),
        {
            "product": p.pk,
            "action": "add",
            "next": reverse("wishlist:page"),
        },
    )
    assert response.status_code == 302
    old_session = client.session.session_key
    client.post(
        reverse("accounts:sign_in"),
        {
            "mobile": "09123456789",
            "next": reverse("wishlist:page"),
        },
    )
    wrong = "00000" if codes[-1] != "00000" else "11111"
    assert client.post(reverse("accounts:verify"), {"code": wrong}).status_code == 200
    assert KEY in client.session
    assert client.post(reverse("accounts:verify"), {"code": codes[-1]}).url == reverse(
        "wishlist:page"
    )
    assert client.session.session_key != old_session
    assert KEY not in client.session
    assert CartItem.objects.get().quantity == (5 if existing else 2)
    assert WishlistItem.objects.filter(product=p).count() == 1
    assert client.get(reverse("wishlist:page")).status_code == 200
    client.post(reverse("accounts:sign_out"))
    assert client.get(reverse("wishlist:page")).status_code == 302
    assert client.get(reverse("cart:page")).context["units"] == 0


@pytest.mark.parametrize(
    "kind,value,period,expected",
    [
        ("percent", 15, "current", 85),
        ("fixed", 20, "current", 80),
        ("percent", 15, "future", 100),
        ("fixed", 20, "past", 100),
    ],
)
def test_cart_current_discount(client, merchandise, kind, value, period, expected):
    from datetime import timedelta

    from apps.catalog.models import Discount

    p, v = merchandise
    act(client, "add", product=p.pk, variant=v.pk, quantity=2)
    now = timezone.now()
    Discount.objects.create(
        product=p,
        kind=kind,
        value=value,
        starts_at=now + timedelta(days=1) if period == "future" else now - timedelta(days=2),
        ends_at=now - timedelta(days=1) if period == "past" else now + timedelta(days=2),
    )
    assert client.get(reverse("cart:page")).context["total"] == 2 * expected


def test_wishlist_route_and_empty_state(client):
    assert client.get(reverse("wishlist:page")).url.startswith(reverse("accounts:sign_in"))
    customer(client)
    result = client.get(reverse("wishlist:page"))
    assert result.status_code == 200
    assert not result.context["items"]
    assert not Cart.objects.exists()


def test_cart_links_and_automatic_update(client, merchandise):
    p, v = merchandise
    act(client, "add", product=p.pk, variant=v.pk, quantity=1)
    page = client.get(reverse("cart:page"))
    url = reverse("catalog:detail", args=[p.slug]) + f"?variant={v.pk}"
    assert page.context["rows"][0]["detail_url"] == url
    assert page.content.count(url.encode()) >= 2
    act(client, "update", variant=v.pk, quantity="۳", automatic="1")
    page = client.get(reverse("cart:page"))
    assert page.context["total"] == 300
    assert page.context["units"] == 3
    assert b"data-auto-quantity" in page.content
    act(client, "update", variant=v.pk, quantity=6, automatic="1")
    assert client.get(reverse("cart:page")).context["units"] == 3


def test_live_variant_resolution(client, merchandise):
    p, v = merchandise
    url = reverse("catalog:selection", args=[p.slug])
    assert client.get(url, {"variant": v.pk}).json()["price"] == 100
    assert client.get(url, {"variant": 999999}).status_code == 400
    v.price = 125
    v.stock = 0
    v.save(update_fields=["price", "stock"])
    result = client.get(url, {"variant": v.pk}).json()
    assert result["price"] == 125 and result["stock"] == 0
    p.status = "archived"
    p.save(update_fields=["status"])
    assert client.get(url, {"variant": v.pk}).status_code == 404


@pytest.mark.parametrize("state", ["disabled", "inactive", "draft", "price"])
def test_cart_revalidates_catalog_changes(client, merchandise, state):
    p, v = merchandise
    user = customer(client)
    act(client, "add", product=p.pk, variant=v.pk, quantity=2)
    if state == "disabled":
        p.selling_enabled = False
        p.save(update_fields=["selling_enabled"])
    elif state == "inactive":
        v.active = False
        v.save(update_fields=["active"])
    elif state == "draft":
        p.status = "draft"
        p.save(update_fields=["status"])
    else:
        v.price = 137
        v.save(update_fields=["price"])
    result = client.get(reverse("cart:page"))
    assert result.context["total"] == (274 if state == "price" else 0)
    assert CartItem.objects.get(cart__customer=user).quantity == 2
    assert result.context["rows"][0]["valid"] == (state == "price")
    if state in {"inactive", "draft"}:
        assert result.context["rows"][0]["title"] == "کالای ناموجود"


def test_merge_receipt_replay_after_session_cleanup_failure(client, merchandise):
    from types import SimpleNamespace

    from django.contrib.messages.storage.fallback import FallbackStorage

    from apps.cart.services import MERGE_OWNER, recover_merge, save_guest

    p, v = merchandise
    user = customer(client)
    session = client.session
    save_guest(session, {v.pk: 2})
    session[MERGE_OWNER] = user.pk
    session["shopping_pending"] = {"action": "favorite", "pk": p.pk}
    original = dict(session)
    request = SimpleNamespace(user=user, session=session)
    request._messages = FallbackStorage(request)
    assert recover_merge(request)
    # Simulate a committed database transaction and stale session snapshot.
    request.session.update(original)
    assert recover_merge(request)
    assert CartItem.objects.get(cart__customer=user).quantity == 2
    assert WishlistItem.objects.filter(customer=user, product=p).count() == 1


def test_pending_save_after_otp_and_relogin(client, merchandise, monkeypatch, settings):
    from apps.accounts import otp
    from apps.notifications import sms

    settings.DEBUG = True
    settings.OTP_CONSOLE_SMS = True
    codes = []
    monkeypatch.setattr(sms, "send_otp", lambda mobile, code: codes.append(code))
    monkeypatch.setattr(otp.secrets, "randbelow", lambda limit: 1234)
    p, v = merchandise
    act(client, "add", product=p.pk, variant=v.pk, quantity=2)
    act(client, "save", variant=v.pk)
    client.post(reverse("accounts:sign_in"), {"mobile": "09123456789"})
    client.post(reverse("accounts:verify"), {"code": codes[-1]})
    assert SavedItem.objects.get().quantity == 2
    assert not CartItem.objects.exists()
    client.post(reverse("accounts:sign_out"))
    assert client.get(reverse("cart:page")).context["saved"] == []
    client.post(reverse("accounts:sign_in"), {"mobile": "09123456789"})
    client.post(reverse("accounts:verify"), {"code": codes[-1]})
    assert client.get(reverse("cart:page")).context["saved"][0]["quantity"] == 2
    act(client, "restore", variant=v.pk)
    assert CartItem.objects.get().quantity == 2


def test_forged_product_variant_pair(client, merchandise):
    p, v = merchandise
    act(client, "add", product=p.pk + 1000, variant=v.pk, quantity=1)
    assert client.get(reverse("cart:page")).context["units"] == 0


@pytest.mark.parametrize("authenticated", [False, True], ids=["guest", "customer"])
def test_cart_reservation_query_budget(client, authenticated):
    """Measure real rendered carts (and saved rows) without fixture setup queries."""
    from datetime import timedelta

    from django.db import connection
    from django.test.utils import CaptureQueriesContext

    from apps.catalog.models import Discount
    from apps.orders.models import InventoryReservation, Order, OrderItem

    assert connection.vendor == "postgresql"
    category = Category.objects.create(name="آزمایش", slug="query-budget")
    owner = User.objects.create_user("09123456788")
    now = timezone.now()
    variants = []
    for index in range(20):
        product, variant = make_product(category, f"budget-{index}", stock=5)
        Discount.objects.create(product=product, kind="percent", value=10)
        order = Order.objects.create(
            customer=owner,
            customer_snapshot={},
            address_snapshot={},
            shipping_snapshot={},
            quote_digest="fixture",
            subtotal=100,
            discount=0,
            shipping_fee=0,
            total=100,
            expires_at=now + timedelta(hours=1),
        )
        item = OrderItem.objects.create(
            order=order,
            variant=variant,
            snapshot={},
            quantity=1,
            original=100,
            effective=100,
            subtotal=100,
        )
        InventoryReservation.objects.create(
            item=item,
            variant=variant,
            quantity=1,
            expires_at=order.expires_at,
        )
        variants.append(variant)
    user = customer(client) if authenticated else None
    cart = Cart.objects.create(customer=user) if user else None
    measurements = []
    for size in (1, 5, 10, 20):
        data = {v.pk: 2 for v in variants[:size]}
        if cart:
            CartItem.objects.filter(cart=cart).delete()
            CartItem.objects.bulk_create(
                CartItem(cart=cart, variant=v, quantity=2, observed_price=100)
                for v in variants[:size]
            )
            SavedItem.objects.filter(customer=user).delete()
            SavedItem.objects.bulk_create(
                SavedItem(customer=user, variant=v, quantity=1) for v in variants[:size]
            )
        else:
            act(client, "clear")
            for v in variants[:size]:
                assert (
                    act(client, "add", product=v.product_id, variant=v.pk, quantity=2).status_code
                    == 302
                )
        with CaptureQueriesContext(connection) as captured:
            response = client.get(reverse("cart:page"))
        assert response.status_code == 200
        assert response.context["total"] == size * 180
        assert response.context["discount"] == size * 20
        assert len(response.context["rows"]) == size
        assert {r["pk"] for r in response.context["rows"]} == set(data)
        assert all(r["maximum"] == 4 and r["valid"] for r in response.context["rows"])
        assert len(response.context["saved"]) == (size if cart else 0)
        assert all(r["maximum"] == 4 for r in response.context["saved"])
        aggregates = sum(
            q["sql"].lstrip().upper().startswith("SELECT SUM(")
            and 'FROM "orders_inventoryreservation"' in q["sql"]
            for q in captured.captured_queries
        )
        measurements.append((size, len(captured), aggregates))
    print(f"CART_QUERY_BUDGET {authenticated=} {measurements=}")
    assert all(aggregates == 0 for _, _, aggregates in measurements)
    # Allow fixed request/session overhead, but not per-row growth.
    assert max(total for _, total, _ in measurements) <= (26 if authenticated else 15)
    assert measurements[-1][1] <= measurements[0][1] + 2


def test_cart_reservation_batch_semantics(client, monkeypatch):
    from datetime import timedelta

    from apps.catalog.models import Attribute, AttributeValue, Product, ProductImage, Variant
    from apps.catalog.services import save_variant, set_status
    from apps.orders.models import InventoryReservation, Order, OrderItem
    from apps.orders.services import available

    now = timezone.now()
    monkeypatch.setattr(timezone, "now", lambda: now)
    category = Category.objects.create(name="آزمایش", slug="reservation-semantics")
    _, plain = make_product(category, "plain", stock=5)
    product = Product.objects.create(
        primary_category=category, slug="variable-reserved", title="متغیر", kind="variable"
    )
    attribute = Attribute.objects.create(name="رنگ")
    product.variation_attributes.add(attribute)
    variants = []
    for name in ("قرمز", "آبی"):
        value = AttributeValue.objects.create(attribute=attribute, name=name)
        variants.append(save_variant(Variant(product=product, price=100, stock=5), [value]))
    first, second = variants
    ProductImage.objects.create(product=product, file="catalog/test.webp", cover=True)
    set_status(product.pk, Product.Status.PUBLISHED)
    owners = [User.objects.create_user(mobile) for mobile in ("09123456788", "09123456787")]

    def reserve(variant, owner, quantity, expires, state="active"):
        order = Order.objects.create(
            customer=owner,
            customer_snapshot={},
            address_snapshot={},
            shipping_snapshot={},
            quote_digest="fixture",
            subtotal=quantity * 100,
            discount=0,
            shipping_fee=0,
            total=quantity * 100,
            expires_at=expires,
        )
        item = OrderItem.objects.create(
            order=order,
            variant=variant,
            snapshot={},
            quantity=quantity,
            original=100,
            effective=100,
            subtotal=quantity * 100,
        )
        return InventoryReservation.objects.create(
            item=item,
            variant=variant,
            quantity=quantity,
            expires_at=expires,
            state=state,
        )

    future = now + timedelta(hours=1)
    reserve(first, owners[0], 2, future)
    reserve(first, owners[1], 3, future)
    expired = reserve(second, owners[0], 4, now)
    reserve(second, owners[1], 4, future, "released")
    reserve(second, owners[1], 1, future)
    user = customer(client)
    cart = Cart.objects.create(customer=user)
    for variant in (plain, first, second):
        CartItem.objects.create(cart=cart, variant=variant, quantity=2, observed_price=100)
        SavedItem.objects.create(customer=user, variant=variant, quantity=1)
    response = client.get(reverse("cart:page"), HTTP_HX_REQUEST="true")
    assert response.status_code == 200
    expected = {plain.pk: 5, first.pk: 0, second.pk: 4}
    for key in ("rows", "saved"):
        rows = response.context[key]
        assert {row["pk"]: row["maximum"] for row in rows} == expected
        assert {row["pk"]: row["valid"] for row in rows} == {
            plain.pk: True,
            first.pk: False,
            second.pk: True,
        }
    assert response.context["total"] == 400
    assert response.context["invalid"]
    assert {v.pk: available(v) for v in (plain, first, second)} == expected
    expired.refresh_from_db()
    assert expired.state == "active"
    assert InventoryReservation.objects.count() == 5
    assert CartItem.objects.filter(cart=cart).count() == 3
    assert SavedItem.objects.filter(customer=user).count() == 3
    assert all(v.stock == 5 for v in (plain, first, second))


def test_mini_cart_authenticated_owner_and_csrf(client, merchandise):
    from django.test import Client

    product, variant = merchandise
    owner = customer(client)
    other = User.objects.create_user("09123456780", mobile_verified_at=timezone.now())
    CartItem.objects.create(cart=Cart.objects.create(customer=other), variant=variant, quantity=1)
    act(client, "add", product=product.pk, variant=variant.pk, quantity=2)
    url = reverse("cart:action", args=["update"])
    response = client.post(url, {"variant": variant.pk, "quantity": 3}, HTTP_X_AWIM_MINI_CART="1")
    assert response.context["units"] == 3
    assert CartItem.objects.get(cart__customer=owner).quantity == 3
    assert CartItem.objects.get(cart__customer=other).quantity == 1
    strict_client = Client(enforce_csrf_checks=True)
    strict_client.cookies.update(client.cookies)
    assert (
        strict_client.post(
            url, {"variant": variant.pk, "quantity": 4}, HTTP_X_AWIM_MINI_CART="1"
        ).status_code
        == 403
    )
    assert CartItem.objects.get(cart__customer=owner).quantity == 3


def test_language_switch_preserves_cart_and_optional_product_content(client, merchandise):
    p, v = merchandise
    p.title_en = "Sample ring"
    p.save(update_fields=["title_en"])
    act(client, "add", product=p.pk, variant=v.pk, quantity=2)
    url = reverse("catalog:detail", args=[p.slug])
    assert client.get(url).content.count(p.title.encode()) > 0
    response = client.post(reverse("storefront-language"), {"language": "en", "next": url})
    assert response.url == url
    response = client.get(url)
    assert b'lang="en" dir="ltr"' in response.content
    assert b"Sample ring" in response.content
    assert p.description in response.content.decode()
    cart = client.get(reverse("cart:page"))
    assert cart.context["units"] == 2
    assert cart.context["total"] == 200
    assert b"Sample ring" in cart.content
    client.post(reverse("storefront-language"), {"language": "fa", "next": url})
    assert b'lang="fa" dir="rtl"' in client.get(url).content
    assert client.get(reverse("cart:page")).context["total"] == 200


def test_explicit_language_survives_customer_session_changes(client, merchandise):
    p, v = merchandise
    client.post(reverse("storefront-language"), {"language": "en", "next": "/"})
    act(client, "add", product=p.pk, variant=v.pk, quantity=1)
    customer(client)
    assert client.get(reverse("accounts:dashboard"))["Content-Language"] == "en"
    client.post(reverse("accounts:sign_out"))
    assert client.get(reverse("accounts:sign_in"))["Content-Language"] == "en"
