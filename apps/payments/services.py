from django.conf import settings
from django.db import transaction
from django.utils import timezone
from django.utils.translation import gettext as _

from apps.cart.services import ShoppingError
from apps.catalog.models import Product, Variant
from apps.orders.models import InventoryReservation, Order, OrderStatusHistory

from .gateway import Result, gateway
from .models import PaymentAttempt

BLOCKING = ("requesting", "ready", "unknown", "verified", "reconcile")


def initiate(order_id, customer):
    provider = gateway()
    with transaction.atomic():
        order = Order.objects.select_for_update().get(pk=order_id, customer=customer)
        if (
            order.total <= 0
            or order.payment != "pending"
            or order.fulfillment != "pending"
            or order.expires_at <= timezone.now()
        ):
            raise ShoppingError(_("The order is not payable."))
        existing = order.payments.filter(state__in=BLOCKING).first()
        if existing:
            return existing
        if (
            not order.items.exists()
            or order.items.exclude(
                reservation__state="active", reservation__expires_at__gt=timezone.now()
            ).exists()
        ):
            raise ShoppingError(_("The reservation is invalid."))
        sandbox = settings.PAYMENT_MODE == "sandbox"
        if sandbox and order.total < 1000:
            raise ShoppingError(_("The amount is below the test minimum."))
        attempt = PaymentAttempt.objects.create(
            order=order,
            amount=order.total,
            provider="zarinpal" if sandbox else "mock",
            environment="sandbox" if sandbox else "test",
        )
    try:
        authority = provider.request(attempt)
    except TimeoutError:
        PaymentAttempt.objects.filter(pk=attempt.pk, state="requesting").update(
            state="unknown", failure="پاسخ درخواست نامشخص است."
        )
    else:
        if not (
            provider.valid_authority(authority) if sandbox else authority == str(attempt.identifier)
        ):
            PaymentAttempt.objects.filter(pk=attempt.pk, state="requesting").update(
                state="unknown", failure="شناسه درگاه نامعتبر است."
            )
        else:
            PaymentAttempt.objects.filter(pk=attempt.pk, state="requesting").update(
                authority=authority, state="ready"
            )
    attempt.refresh_from_db()
    return attempt


def verify(attempt):
    provider = gateway()
    expected = ("zarinpal", "sandbox") if settings.PAYMENT_MODE == "sandbox" else ("mock", "test")
    if (attempt.provider, attempt.environment) != expected or not attempt.authority:
        raise ShoppingError(_("The payment identifier is invalid."))
    try:
        result = provider.verify(attempt)
    except TimeoutError:
        result = Result("unknown", code="verification_timeout")
    with transaction.atomic():
        order = Order.objects.select_for_update().get(pk=attempt.order_id)
        attempt = PaymentAttempt.objects.select_for_update().get(pk=attempt.pk)
        if attempt.state in ("verified", "reconcile", "failed", "cancelled"):
            return attempt
        if (
            not isinstance(result, Result)
            or result.state not in ("verified", "unknown", "failed", "cancelled")
            or (result.state == "verified" and not result.reference)
        ):
            result = Result("unknown", code="invalid_response")
        attempt.failure = ""
        attempt.response_code = result.code
        attempt.state = result.state
        if result.state == "verified":
            attempt.reference = result.reference
            attempt.verified_at = timezone.now()
            items = list(order.items.order_by("variant_id"))
            ids = [item.variant_id for item in items]
            list(
                Product.objects.select_for_update()
                .filter(pk__in=Variant.objects.filter(pk__in=ids).values("product_id"))
                .order_by("pk")
            )
            variants = {
                v.pk: v
                for v in Variant.objects.select_for_update().filter(pk__in=ids).order_by("pk")
            }
            reservations = {
                r.item_id: r
                for r in InventoryReservation.objects.select_for_update().filter(item__order=order)
            }
            now = timezone.now()
            valid = (
                order.payment == "pending"
                and order.fulfillment == "pending"
                and order.expires_at > now
                and attempt.amount == order.total
                and attempt.currency == "IRT"
                and bool(items)
                and all(
                    i.pk in reservations
                    and reservations[i.pk].state == "active"
                    and reservations[i.pk].expires_at > now
                    and reservations[i.pk].quantity == i.quantity
                    and reservations[i.pk].variant_id == i.variant_id
                    and variants[i.variant_id].stock >= i.quantity
                    for i in items
                )
            )
            if valid:
                for item in items:
                    variant = variants[item.variant_id]
                    variant.stock -= item.quantity
                    variant.save(update_fields=["stock"])
                    reservation = reservations[item.pk]
                    reservation.state = "consumed"
                    reservation.save(update_fields=["state"])
                order.payment = "paid"
                order.save(update_fields=["payment"])
                OrderStatusHistory.objects.create(
                    order=order,
                    previous=order.fulfillment,
                    current=order.fulfillment,
                    reason="تأیید پرداخت آزمایشی",
                )
            else:
                attempt.state = "reconcile"
                attempt.failure = "پرداخت تأیید شد؛ تکمیل موجودی امکان‌پذیر نیست."
        attempt.save()
        return attempt
