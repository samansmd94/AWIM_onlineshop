from io import StringIO
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.core.management import call_command
from django.urls import reverse

from apps.cart.services import ShoppingError
from apps.payments.evidence import verified_attempts
from apps.payments.services import initiate, verify
from apps.payments.zarinpal import ProductionAdapter
from config.settings.payment import production_payment_config
from tests.test_orders import merchandise as merchandise
from tests.test_payments import purchase as purchase

MERCHANT = "11111111-1111-1111-1111-111111111111"
AUTHORITY = "A" + "1" * 35


@pytest.fixture
def live_mock(settings):
    settings.PAYMENT_MODE = "production"
    settings.PAYMENT_ALLOW_MOCK = False
    settings.ZARINPAL_NETWORK_ENABLED = True
    settings.ZARINPAL_MERCHANT_ID = MERCHANT
    settings.ZARINPAL_CALLBACK_URL = "https://shop.example.test/payments/callback/"
    transport = Mock(return_value={"data": {"code": 100, "authority": AUTHORITY}, "errors": []})
    settings.ZARINPAL_TRANSPORT = transport
    return transport


@pytest.mark.django_db
def test_production_payment_lifecycle(purchase, live_mock, client):
    user, order, variant = purchase
    response = client.post(reverse("payments:start", args=[order.pk]))
    assert response.url == "https://payment.zarinpal.com/pg/StartPay/" + AUTHORITY
    attempt = order.payments.get()
    assert attempt.environment == "production" and attempt.amount == order.total
    assert len(attempt.merchant_fingerprint) == 64
    assert live_mock.call_args.args[1]["amount"] == order.total * 10
    assert live_mock.call_args.args[1]["currency"] == "IRR"
    live_mock.return_value = {"data": {"code": 100, "ref_id": 123}, "errors": []}
    callback = reverse("payments:callback")
    for _ in range(2):
        assert client.get(callback, {"Authority": AUTHORITY, "Status": "OK"}).status_code == 200
    assert live_mock.call_count == 2
    order.refresh_from_db()
    variant.refresh_from_db()
    assert order.payment == "paid" and variant.stock == 0
    assert verified_attempts(order_id=order.pk, amount=order.total).exists()
    assert client.get(callback, {"Authority": AUTHORITY, "Status": "NOK"}).status_code == 200
    assert live_mock.call_count == 2


@pytest.mark.django_db
@pytest.mark.parametrize(
    "query",
    [
        "",
        "Authority=bad&Status=OK",
        f"Authority={AUTHORITY}",
        f"Authority={AUTHORITY}&Status=OK&Status=NOK",
        f"Authority={AUTHORITY}&Authority={AUTHORITY}&Status=OK",
        f"Authority={AUTHORITY}&Status=other",
    ],
)
def test_callback_rejects_malformed(purchase, live_mock, client, query):
    user, order, _ = purchase
    initiate(order.pk, user)
    assert client.get(reverse("payments:callback") + "?" + query).status_code == 404
    live_mock.assert_called_once()


@pytest.mark.django_db
def test_cancelled_callback_requires_authoritative_reconciliation(purchase, live_mock, client):
    user, order, _ = purchase
    attempt = initiate(order.pk, user)
    assert (
        client.get(
            reverse("payments:callback"), {"Authority": AUTHORITY, "Status": "NOK"}
        ).status_code
        == 200
    )
    attempt.refresh_from_db()
    assert attempt.state == "ready"
    assert initiate(order.pk, user).pk == attempt.pk
    live_mock.assert_called_once()
    live_mock.return_value = {"data": {"code": 100, "ref_id": 123}}
    out = StringIO()
    call_command("reconcile_payment", str(attempt.identifier), "--verify", stdout=out)
    assert "verified" in out.getvalue()
    call_command("reconcile_payment", str(attempt.identifier), "--verify", stdout=out)
    assert live_mock.call_count == 2


@pytest.mark.django_db
def test_merchant_change_blocks_verification(purchase, live_mock, settings):
    user, order, _ = purchase
    attempt = initiate(order.pk, user)
    settings.ZARINPAL_MERCHANT_ID = "22222222-2222-2222-2222-222222222222"
    with pytest.raises(ShoppingError):
        verify(attempt)
    live_mock.assert_called_once()


@pytest.mark.parametrize(
    "data,state",
    [
        ({"code": 101}, "unknown"),
        ({"code": 101, "ref_id": 123}, "unknown"),
        ({"code": 101, "ref_id": 123, "amount": 1000, "authority": AUTHORITY}, "verified"),
        ({"code": 101, "ref_id": 123, "amount": 999, "authority": AUTHORITY}, "unknown"),
        ({"code": 100, "ref_id": True}, "unknown"),
        ({"code": 100, "ref_id": 123, "authority": "S" + "1" * 35}, "unknown"),
    ],
)
def test_authoritative_response_matrix(data, state):
    provider = ProductionAdapter(
        MERCHANT, "https://shop.example.test/payments/callback/", Mock(return_value={"data": data})
    )
    attempt = SimpleNamespace(amount=100, currency="IRT", authority=AUTHORITY)
    assert provider.verify(attempt).state == state


@pytest.mark.parametrize(
    "mode,network", [("mock", "0"), ("sandbox", "0"), ("disabled", "1"), ("production", "1")]
)
def test_invalid_production_configuration(monkeypatch, mode, network):
    monkeypatch.setenv("PAYMENT_MODE", mode)
    monkeypatch.setenv("ZARINPAL_NETWORK_ENABLED", network)
    monkeypatch.setenv("ZARINPAL_MERCHANT_ID", "")
    monkeypatch.setenv("ZARINPAL_CALLBACK_URL", "")
    with pytest.raises(ImproperlyConfigured):
        production_payment_config()


@pytest.mark.django_db
def test_explicit_rejection_and_ambiguous_request(purchase, live_mock):
    user, order, _ = purchase
    live_mock.return_value = {"data": [], "errors": {"code": -14}}
    rejected = initiate(order.pk, user)
    assert rejected.state == "failed"
    live_mock.side_effect = TimeoutError
    unknown = initiate(order.pk, user)
    assert unknown.state == "unknown" and unknown.pk != rejected.pk
    assert initiate(order.pk, user).pk == unknown.pk
    assert live_mock.call_count == 2


@pytest.mark.django_db
@pytest.mark.parametrize("late", [False, True])
def test_101_recovery_with_explicit_evidence(purchase, live_mock, late):
    from apps.orders.services import release

    user, order, variant = purchase
    attempt = initiate(order.pk, user)
    live_mock.return_value = {"data": {"code": 101}}
    assert verify(attempt).state == "unknown"
    if late:
        release(order.pk, user)
    live_mock.return_value = {
        "data": {"code": 101, "ref_id": 123, "amount": order.total * 10, "authority": AUTHORITY}
    }
    assert verify(attempt).state == ("reconcile" if late else "verified")
    assert verify(attempt).state == ("reconcile" if late else "verified")
    order.refresh_from_db()
    variant.refresh_from_db()
    assert variant.stock == (1 if late else 0)
    assert order.payment == ("pending" if late else "paid")
    assert live_mock.call_count == 3


@pytest.mark.django_db
def test_production_review_and_fulfillment_evidence(purchase, live_mock):
    from django.db import connection

    from apps.accounts.models import User
    from apps.orders.services import advance_fulfillment
    from apps.reviews.services import moderate, submit

    user, order, variant = purchase
    attempt = initiate(order.pk, user)
    live_mock.return_value = {"data": {"code": 100, "ref_id": 123}}
    assert verify(attempt).state == "verified"
    with connection.cursor() as cursor:
        cursor.execute("SET LOCAL green_jewelry.allow_test_review_payments = 'off'")
    actor = User.objects.create_superuser("09123456780", password="fixture-password")
    review = submit(user, variant.product, 5)
    moderate(actor, review.pk, "approve", review.revisions.first().pk)
    advance_fulfillment(order.pk, actor, "confirmed")
    review.refresh_from_db()
    assert review.published_id
    order.refresh_from_db()
    order.payment = "refunded"
    order.save(update_fields=["payment"])
    review.refresh_from_db()
    assert review.published_id is None


def test_production_transport_sanitizes_failure(live_mock, monkeypatch):
    from apps.payments import transport

    wire = Mock()
    wire.getresponse.side_effect = TimeoutError(MERCHANT)
    factory = Mock(return_value=wire)
    monkeypatch.setattr(transport.http.client, "HTTPSConnection", factory)
    with pytest.raises(OSError, match="Production response unresolved") as caught:
        transport.production_transport(
            "https://payment.zarinpal.com/pg/v4/payment/verify.json", {"merchant_id": MERCHANT}
        )
    assert caught.value.__context__ is None and caught.value.__cause__ is None
    assert MERCHANT not in str(caught.value)
    factory.assert_called_once()
    wire.request.assert_called_once()
    with pytest.raises(ValueError):
        transport.production_transport("https://sandbox.zarinpal.com/pg/v4/payment/verify.json", {})
    factory.assert_called_once()


@pytest.mark.django_db
def test_conflicting_reference_rolls_back_inventory(purchase, live_mock):
    from apps.payments.models import PaymentAttempt

    user, order, variant = purchase
    PaymentAttempt.objects.create(
        order=order,
        amount=order.total,
        provider="zarinpal",
        environment="production",
        state="failed",
        reference="123",
    )
    attempt = initiate(order.pk, user)
    live_mock.return_value = {"data": {"code": 100, "ref_id": 123}}
    assert verify(attempt).state == "unknown"
    attempt.refresh_from_db()
    order.refresh_from_db()
    variant.refresh_from_db()
    assert attempt.response_code == "reference_conflict" and attempt.reference is None
    assert order.payment == "pending" and variant.stock == 1
    assert order.items.get().reservation.state == "active"
    assert initiate(order.pk, user).pk == attempt.pk


@pytest.mark.django_db(transaction=True)
def test_concurrent_production_verification(purchase, live_mock):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event

    from django.db import close_old_connections, connection

    from apps.payments.models import PaymentAttempt

    user, order, variant = purchase
    attempt = initiate(order.pk, user)
    gate = Event()
    live_mock.reset_mock()

    def reply(url, payload, **kwargs):
        assert not connection.in_atomic_block
        assert gate.wait(5)
        return {"data": {"code": 100, "ref_id": 123}}

    live_mock.side_effect = reply

    def worker():
        close_old_connections()
        try:

            def observe(execute, sql, params, many, context):
                if "SELECT pg_advisory_lock(" in sql:
                    gate.set()
                return execute(sql, params, many, context)

            with connection.execute_wrapper(observe):
                return verify(PaymentAttempt.objects.get(pk=attempt.pk)).state
        finally:
            connection.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(worker) for _ in range(2)]
        assert [f.result(timeout=10) for f in futures] == ["verified", "verified"]
    assert live_mock.call_count == 1
    variant.refresh_from_db()
    assert variant.stock == 0 and order.history.count() == 2
