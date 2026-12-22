import pytest
from django.test import Client
from django.urls import reverse

from apps.accounts.models import User
from apps.notifications.orders import notify
from apps.orders.models import OperationalEvent
from apps.payments.models import MockReceipt
from apps.payments.services import initiate
from tests.test_orders import merchandise as merchandise
from tests.test_payments import purchase as purchase

pytestmark = pytest.mark.django_db


def test_operations(purchase):
    user, order, variant = purchase
    client = Client()
    actor = User.objects.create_superuser("09123456778", password="testpass")
    client.post(reverse("admin:login"), {"username": actor.mobile, "password": "testpass"})
    desk = reverse("order-desk", args=[order.pk])
    dashboard = reverse("operations")
    assert client.get(dashboard).status_code == 200
    assert client.get(desk).status_code == 200
    assert notify(order.history.get()) == notify(order.history.get())
    assert OperationalEvent.objects.count() == 1
    assert client.post(desk, {"kind": "refund", "note": "test"}).status_code == 200
    attempt = initiate(order.pk, user)
    MockReceipt.objects.create(attempt=attempt, outcome="success")
    data = {"action": "verify", "id": attempt.pk}
    assert client.post(desk, data).status_code == 403
    assert client.post(desk, {**data, "confirm": "yes"}).status_code == 302
    assert client.get(dashboard).context["sales"]["total"] == 0
    assert client.post(desk, {"kind": "refund", "note": "test"}).status_code == 302
    event = OperationalEvent.objects.get(kind="refund")
    for decision in ("approve", "reject"):
        assert (
            client.post(desk, {"id": event.pk, "action": decision, "reason": "test"}).status_code
            == 302
        )
    assert event.decision.kind == "approve"
    order.refresh_from_db()
    assert order.payment == "paid"
    actor.is_superuser = False
    actor.save()
    assert client.get(desk).status_code == 403 and client.get(dashboard).status_code == 403


def test_verified_projection(purchase):
    from datetime import timedelta

    from django.utils import timezone

    from apps.orders.operations import TEHRAN, report
    from apps.payments.models import PaymentAttempt

    _, order, _ = purchase
    order.payment = "paid"
    order.save(update_fields=["payment"])
    assert report()["sales"]["count"] == 0
    now = timezone.now()
    PaymentAttempt.objects.create(
        order=order,
        amount=order.total,
        currency="IRT",
        provider="zarinpal",
        environment="production",
        state="verified",
        verified_at=now,
        authority="A" + "1" * 35,
        reference="1234",
        merchant_fingerprint="a" * 64,
        response_code="100",
    )
    today = now.astimezone(TEHRAN).date()
    current = report(today, today)
    assert current["sales"] == {"count": 1, "total": order.total, "shipping": order.shipping_fee}
    assert current["products"][0]["units"] == order.items.get().quantity
    assert report(today + timedelta(days=1))["sales"]["total"] == 0
