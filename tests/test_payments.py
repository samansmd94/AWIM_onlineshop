import uuid
from concurrent.futures import ThreadPoolExecutor

import pytest
from django.db import close_old_connections
from django.urls import reverse
from django.utils import timezone

from apps.cart.services import ShoppingError
from apps.orders.services import create_order, digest, release, review
from apps.payments.models import MockReceipt
from apps.payments.services import initiate, verify
from tests.test_orders import merchandise as merchandise
from tests.test_orders import setup_customer
from tests.test_shopping import customer

pytestmark = pytest.mark.django_db


@pytest.fixture
def purchase(client, merchandise, settings):
    settings.PAYMENT_MODE = "mock"
    variant, city = merchandise
    user = customer(client)
    address = setup_customer(user, variant, city)
    order = create_order(user, address.pk, uuid.uuid4(), digest(review(user, address.pk)))
    return user, order, variant


def test_payment_exactly_once(purchase):
    user, order, variant = purchase
    attempt = initiate(order.pk, user)
    assert initiate(order.pk, user).pk == attempt.pk
    MockReceipt.objects.create(attempt=attempt, outcome="success")
    assert verify(attempt).state == "verified"
    assert verify(attempt).state == "verified"
    order.refresh_from_db()
    variant.refresh_from_db()
    assert order.payment == "paid"
    assert variant.stock == 0
    assert order.items.get().reservation.state == "consumed"
    assert order.history.count() == 2


@pytest.mark.parametrize("outcome", ["failed", "cancelled"])
def test_payment_retry(purchase, outcome):
    user, order, variant = purchase
    attempt = initiate(order.pk, user)
    MockReceipt.objects.create(attempt=attempt, outcome=outcome)
    assert verify(attempt).state == outcome
    assert initiate(order.pk, user).pk != attempt.pk
    variant.refresh_from_db()
    assert variant.stock == 1


def test_payment_timeout_blocks_retry(purchase, settings):
    user, order, _ = purchase
    settings.MOCK_PAYMENT_REQUEST_TIMEOUT = True
    attempt = initiate(order.pk, user)
    assert attempt.state == "unknown"
    assert initiate(order.pk, user).pk == attempt.pk


@pytest.mark.parametrize("expired", [True, False])
def test_payment_late_reconciliation(purchase, expired, monkeypatch):
    user, order, variant = purchase
    attempt = initiate(order.pk, user)
    if expired:
        monkeypatch.setattr(timezone, "now", lambda: order.expires_at)
    else:
        release(order.pk, user)
    MockReceipt.objects.create(attempt=attempt, outcome="success")
    assert verify(attempt).state == "reconcile"
    order.refresh_from_db()
    variant.refresh_from_db()
    assert order.payment == "pending"
    assert variant.stock == 1
    with pytest.raises(ShoppingError):
        initiate(order.pk, user)


def test_payment_forged_callback_and_timeout(client, purchase, settings):
    user, order, variant = purchase
    attempt = initiate(order.pk, user)
    assert (
        client.get(
            reverse("payments:callback"), {"Authority": attempt.authority, "Status": "OK"}
        ).status_code
        == 200
    )
    attempt.refresh_from_db()
    assert attempt.state == "unknown"
    MockReceipt.objects.create(attempt=attempt, outcome="success")
    settings.MOCK_PAYMENT_VERIFY_TIMEOUT = True
    assert verify(attempt).state == "unknown"
    assert initiate(order.pk, user).pk == attempt.pk
    settings.MOCK_PAYMENT_VERIFY_TIMEOUT = False
    assert verify(attempt).state == "verified"
    variant.refresh_from_db()
    assert variant.stock == 0


@pytest.mark.django_db(transaction=True)
def test_concurrent_payment_callbacks(purchase):
    from apps.catalog.models import CommercialChange

    user, order, variant = purchase
    attempt = initiate(order.pk, user)
    MockReceipt.objects.create(attempt=attempt, outcome="success")

    def worker():
        close_old_connections()
        try:
            return verify(attempt).state
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(lambda _: worker(), range(2))) == ["verified", "verified"]
    variant.refresh_from_db()
    assert variant.stock == 0
    assert order.history.count() == 2
    movement = CommercialChange.objects.get(kind="sale", order_id=order.pk)
    assert movement.after == 0 and movement.variant_id == variant.pk


def test_financial_history_guard(purchase):
    from django.db import IntegrityError, transaction

    user, order, _ = purchase
    attempt = initiate(order.pk, user)
    with pytest.raises(IntegrityError), transaction.atomic():
        order.payments.update(amount=1)
    with pytest.raises(IntegrityError), transaction.atomic():
        attempt.delete()


def test_payment_rollback_and_recovery(purchase, monkeypatch):
    from apps.orders.models import OrderStatusHistory

    user, order, variant = purchase
    attempt = initiate(order.pk, user)
    MockReceipt.objects.create(attempt=attempt, outcome="success")
    with monkeypatch.context() as patch:

        def fail(*args, **kwargs):
            raise RuntimeError("local failure")

        patch.setattr(OrderStatusHistory.objects, "create", fail)
        with pytest.raises(RuntimeError):
            verify(attempt)
    variant.refresh_from_db()
    order.refresh_from_db()
    assert variant.stock == 1 and order.payment == "pending"
    assert order.items.get().reservation.state == "active"
    assert verify(attempt).state == "verified"
    variant.refresh_from_db()
    assert variant.stock == 0


def test_payment_configuration_fail_closed(purchase, settings):
    user, order, _ = purchase
    settings.PAYMENT_ALLOW_MOCK = False
    with pytest.raises(ValueError):
        initiate(order.pk, user)
    assert not order.payments.exists()


def test_payment_admin_read_only(purchase, client):
    from apps.accounts.models import User

    staff = User.objects.create_superuser("09123456780", password="test-only-password")
    client.post(
        reverse("admin:login"), {"username": staff.mobile, "password": "test-only-password"}
    )
    admin_client = client
    user, order, _ = purchase
    attempt = initiate(order.pk, user)
    url = reverse("admin:payments_paymentattempt_change", args=[attempt.pk])
    assert admin_client.get(url).status_code == 200
    assert admin_client.post(url, {"state": "verified"}).status_code == 403
    attempt.refresh_from_db()
    assert attempt.state == "ready"


@pytest.mark.django_db(transaction=True)
def test_concurrent_payment_initiation(purchase):
    user, order, _ = purchase

    def worker(_):
        close_old_connections()
        try:
            return initiate(order.pk, user).pk
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        ids = list(pool.map(worker, range(2)))
    assert ids[0] == ids[1]
    assert order.payments.count() == 1


def test_payment_invalid_provider_response(purchase, monkeypatch):
    from apps.payments.gateway import MockGateway

    user, order, _ = purchase
    attempt = initiate(order.pk, user)
    monkeypatch.setattr(MockGateway, "verify", lambda self, attempt: {"state": "verified"})
    assert verify(attempt).state == "unknown"
    assert initiate(order.pk, user).pk == attempt.pk


def test_payment_browser_amount_ignored(client, purchase):
    _, order, _ = purchase
    response = client.post(reverse("payments:start", args=[order.pk]), {"amount": 1})
    assert response.status_code == 302
    assert order.payments.get().amount == order.total


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("operation", ["cancel", "expire", "stock"])
def test_concurrent_payment_inventory_operations(purchase, operation, monkeypatch):
    from threading import Barrier

    from apps.catalog.services import adjust_stock

    user, order, variant = purchase
    attempt = initiate(order.pk, user)
    MockReceipt.objects.create(attempt=attempt, outcome="success")
    if operation == "expire":
        monkeypatch.setattr(timezone, "now", lambda: order.expires_at)
    barrier = Barrier(2)

    def worker(action):
        close_old_connections()
        try:
            barrier.wait(timeout=5)
            return action()
        except ShoppingError:
            return None
        finally:
            close_old_connections()

    def other():
        if operation == "stock":
            return adjust_stock(variant.pk, delta=1)
        return release(order.pk, user, expired=operation == "expire")

    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(worker, lambda: verify(attempt))
        second = pool.submit(worker, other)
        first.result(timeout=15)
        second.result(timeout=15)
    order.refresh_from_db()
    variant.refresh_from_db()
    attempt.refresh_from_db()
    if operation == "stock":
        assert attempt.state == "verified"
        assert variant.stock == 1
    elif attempt.state == "verified":
        assert order.payment == "paid" and variant.stock == 0
    else:
        assert attempt.state == "reconcile"
        assert order.payment == "pending" and variant.stock == 1


def test_payment_cross_account_and_unknown_authority(client, purchase):
    from apps.accounts.models import User

    user, order, _ = purchase
    initiate(order.pk, user)
    other = User.objects.create_user("09123456782")
    with pytest.raises(type(order).DoesNotExist):
        initiate(order.pk, other)
    assert client.get(reverse("payments:callback"), {"Authority": "unknown"}).status_code == 404


@pytest.mark.django_db(transaction=True)
def test_payment_guard_migration_reversal(purchase):
    from django.db import IntegrityError, connection, transaction
    from django.db.migrations.executor import MigrationExecutor

    user, order, _ = purchase
    attempt = initiate(order.pk, user)
    try:
        MigrationExecutor(connection).migrate([("payments", "0001_initial")])
        assert order.payments.values_list("pk", flat=True).get() == attempt.pk
    finally:
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())
    with pytest.raises(IntegrityError), transaction.atomic():
        order.payments.update(amount=1)
    assert order.payments.get().amount == order.total


def test_sandbox_shared_lifecycle(purchase, settings, client):
    from unittest.mock import Mock

    from apps.catalog.models import Variant
    from apps.payments.evidence import verified_attempts

    user, order, variant = purchase
    # Use a separately priced fictional order fixture, not a real transaction.
    settings.PAYMENT_MODE = "sandbox"
    settings.ZARINPAL_MERCHANT_ID = "11111111-1111-1111-1111-111111111111"
    settings.ZARINPAL_CALLBACK_URL = "http://localhost:8000/payments/callback/"
    authority = "S" + "1" * 35
    transport = Mock(
        side_effect=[
            {"data": {"code": 100, "authority": authority}},
            {"data": {"code": 100, "ref_id": 123}},
            {"data": {"code": 100, "ref_id": 123}},
        ]
    )
    settings.ZARINPAL_TRANSPORT = transport
    # Existing fixture is below the conservative SDK minimum. Create a fresh
    # order using the actual checkout service with an eligible test price.
    Variant.objects.filter(pk=variant.pk).update(price=2000)
    release(order.pk, user)
    from apps.cart.models import Cart, CartItem

    CartItem.objects.create(cart=Cart.objects.get(customer=user), variant=variant, quantity=1)
    address = user.addresses.first()
    order = create_order(user, address.pk, uuid.uuid4(), digest(review(user, address.pk)))
    response = client.post(reverse("payments:start", args=[order.pk]))
    assert response.status_code == 302
    assert response.url == "https://sandbox.zarinpal.com/pg/StartPay/" + authority
    attempt = order.payments.get()
    assert attempt.provider == "zarinpal" and attempt.environment == "sandbox"
    callback = reverse("payments:callback")
    assert client.get(callback, {"Authority": authority, "Status": "NOK"}).status_code == 200
    assert transport.call_count == 1
    assert order.items.get().reservation.state == "active"
    transport.side_effect = [
        TimeoutError(),
        {"data": {"code": 100, "ref_id": 123, "amount": 1}},
        {"data": {"code": 100, "ref_id": 123}},
    ]
    for _ in range(2):
        assert client.get(callback, {"Authority": authority, "Status": "OK"}).status_code == 200
        order.refresh_from_db()
        variant.refresh_from_db()
        assert order.payment == "pending" and variant.stock == 1
        assert order.items.get().reservation.state == "active"
    assert verify(attempt).state == "verified"
    for _ in range(2):
        assert (
            client.get(
                reverse("payments:callback"), {"Authority": authority, "Status": "OK"}
            ).status_code
            == 200
        )
    order.refresh_from_db()
    variant.refresh_from_db()
    assert order.payment == "paid" and variant.stock == 0
    assert order.items.get().reservation.state == "consumed"
    assert order.history.count() == 2 and transport.call_count == 4
    settings.PAYMENT_ALLOW_MOCK = False
    assert not verified_attempts(order_id=order.pk, amount=order.total).exists()


@pytest.mark.parametrize("language", ["fa", "en"])
def test_language_switch_checkout_and_mock_purchase(client, merchandise, settings, language):
    from apps.orders.models import Order

    settings.PAYMENT_MODE = "mock"
    variant, city = merchandise
    user = customer(client)
    address = setup_customer(user, variant, city)
    url = reverse("orders:checkout", args=["review"])
    client.post(reverse("orders:checkout", args=["address"]), {"address": address.pk})
    client.get(url)
    original_digest = client.session["checkout_quote"]["digest"]
    client.post(reverse("storefront-language"), {"language": language, "next": url})
    localized = client.get(url)
    assert localized["Content-Language"] == language
    assert client.session["checkout_quote"]["digest"] == original_digest
    response = client.post(url, {"token": localized.context["token"]})
    assert response.status_code == 302
    order = Order.objects.get()
    assert order.total == 120
    attempt = initiate(order.pk, user)
    MockReceipt.objects.create(attempt=attempt, outcome="success")
    assert verify(attempt).state == "verified"
    order.refresh_from_db()
    assert order.payment == "paid"
    assert client.get(reverse("orders:detail", args=[order.pk]))["Content-Language"] == language


@pytest.mark.parametrize("paid", [True, False])
def test_restore_preserves_purchase(purchase, paid):
    from apps.accounts.models import User
    from apps.catalog.services import restore_archived_product, set_status
    from apps.orders.models import InventoryReservation, Order, OrderItem
    from apps.payments.models import PaymentAttempt

    user, order, variant = purchase
    attempt = initiate(order.pk, user)
    if paid:
        MockReceipt.objects.create(attempt=attempt, outcome="success")
        verify(attempt)
    actor = User.objects.create_superuser("09123456777", password="test-password")
    archived = set_status(variant.product_id, "archived")

    def snapshot():
        return [
            list(model.objects.order_by("pk").values())
            for model in (InventoryReservation, Order, OrderItem, PaymentAttempt, type(variant))
        ]

    before = snapshot()
    restore_archived_product(
        archived.pk, actor=actor, expected_version=archived.updated_at.isoformat()
    )
    assert snapshot() == before


def test_missing_authority_support(purchase, client, settings, monkeypatch):
    from apps.orders.services import available
    from apps.payments.services import recover_mock

    user, order, variant = purchase
    settings.MOCK_PAYMENT_REQUEST_TIMEOUT = True
    attempt = initiate(order.pk, user)
    assert attempt.state == "unknown" and not attempt.authority
    for language, text in [
        ("fa", "درخواست پرداخت در حال بررسی است"),
        ("en", "Payment initiation is under review"),
    ]:
        client.cookies[settings.LANGUAGE_COOKIE_NAME] = language
        body = client.get(reverse("orders:detail", args=[order.pk])).content.decode()
        assert text in body and reverse("payments:start", args=[order.pk]) not in body
        assert client.post(reverse("payments:start", args=[order.pk])).status_code == 302
    assert order.payments.count() == 1
    with pytest.raises(ShoppingError):
        release(order.pk, user)
    with monkeypatch.context() as patch:
        patch.setattr(timezone, "now", lambda: order.expires_at)
        assert release(order.pk, expired=True).fulfillment == "pending"
        assert available(variant) == 0
    restored = recover_mock(attempt)
    assert restored.authority == str(attempt.identifier)
    assert initiate(order.pk, user).pk == attempt.pk
    MockReceipt.objects.create(attempt=attempt, outcome="failed")
    assert verify(restored).state == "failed"
    settings.MOCK_PAYMENT_REQUEST_TIMEOUT = False
    assert initiate(order.pk, user).pk != attempt.pk


@pytest.mark.django_db(transaction=True)
def test_initiation_race_and_interrupted_verifier(purchase, monkeypatch):
    from threading import Event

    from apps.payments.gateway import MockGateway

    user, order, variant = purchase
    entered, finish = Event(), Event()

    def request(self, attempt):
        assert not entered.is_set()
        entered.set()
        assert finish.wait(5)
        return str(attempt.identifier)

    monkeypatch.setattr(MockGateway, "request", request)

    def worker():
        try:
            return initiate(order.pk, user)
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(worker)
        assert entered.wait(5)
        second = pool.submit(worker).result(timeout=4)
        finish.set()
        attempt = first.result(timeout=4)
    assert second.pk == attempt.pk and order.payments.count() == 1
    MockReceipt.objects.create(attempt=attempt, outcome="success")

    def crash(*args):
        raise RuntimeError("interrupted")

    with monkeypatch.context() as patch:
        patch.setattr(MockGateway, "verify", crash)
        with pytest.raises(RuntimeError):
            verify(attempt)

    def retry():
        try:
            return verify(attempt)
        finally:
            close_old_connections()

    with ThreadPoolExecutor() as pool:
        assert pool.submit(retry).result(timeout=5).state == "verified"
    variant.refresh_from_db()
    assert variant.stock == 0 and order.history.count() == 2
