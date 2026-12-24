from django.db import DatabaseError, IntegrityError, connection, transaction
from django.utils import timezone
from django.utils.translation import gettext as _

from apps.cart.services import ShoppingError
from apps.catalog.models import Product, Variant
from apps.notifications.orders import notify
from apps.orders.models import InventoryReservation, Order, OrderStatusHistory
from config.operations import payment_event

from .gateway import RequestRejected, Result, configured_provider, gateway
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
        from apps.store.services import ensure_open

        ensure_open()
        if (
            not order.items.exists()
            or order.items.exclude(
                reservation__state="active", reservation__expires_at__gt=timezone.now()
            ).exists()
        ):
            raise ShoppingError(_("The reservation is invalid."))
        provider_name, environment = configured_provider()
        if environment == "sandbox" and order.total < 1000:
            raise ShoppingError(_("The amount is below the test minimum."))
        if provider_name == "zarinpal" and order.total > 100_000_000:
            raise ShoppingError(_("Payment is currently unavailable."))
        attempt = PaymentAttempt.objects.create(
            order=order,
            amount=order.total,
            provider=provider_name,
            environment=environment,
            merchant_fingerprint=getattr(provider, "merchant_fingerprint", ""),
        )
    try:
        authority = provider.request(attempt)
    except RequestRejected:
        PaymentAttempt.objects.filter(pk=attempt.pk, state="requesting").update(
            state="failed", response_code="request_rejected"
        )
    except (TimeoutError, OSError, ValueError):
        PaymentAttempt.objects.filter(pk=attempt.pk, state="requesting").update(
            state="unknown", failure="پاسخ درخواست نامشخص است."
        )
    else:
        if not (
            provider.valid_authority(authority)
            if provider_name == "zarinpal"
            else authority == str(attempt.identifier)
        ):
            PaymentAttempt.objects.filter(pk=attempt.pk, state="requesting").update(
                state="unknown", failure="شناسه درگاه نامعتبر است."
            )
        else:
            try:
                with transaction.atomic():
                    PaymentAttempt.objects.filter(pk=attempt.pk, state="requesting").update(
                        authority=authority, state="ready"
                    )
            except DatabaseError:
                PaymentAttempt.objects.filter(pk=attempt.pk, state="requesting").update(
                    state="unknown", failure="request_persistence_unresolved"
                )
    attempt.refresh_from_db()
    payment_event(attempt.state)
    return attempt


def matches_provider(attempt, provider):
    if (attempt.provider, attempt.environment) != configured_provider():
        return False
    if attempt.provider == "zarinpal":
        # Historical sandbox rows lack a merchant binding; do not reinterpret them.
        return (
            bool(attempt.merchant_fingerprint)
            and attempt.merchant_fingerprint == provider.merchant_fingerprint
        )
    return True


@transaction.atomic
def recover_mock(attempt):
    """Only the simulator defines its authority as the saved public UUID."""
    if configured_provider() != ("mock", "test"):
        raise ShoppingError(_("Verification unavailable."))
    current = PaymentAttempt.objects.select_for_update().get(pk=attempt.pk)
    if (current.provider, current.environment, current.state) != (
        "mock",
        "test",
        "unknown",
    ) or current.authority:
        raise ShoppingError(_("Verification unavailable."))
    current.authority = str(current.identifier)
    current.state = "ready"
    current.failure = ""
    current.save(update_fields=["authority", "state", "failure"])
    return current


def verify(attempt):
    # Direct PostgreSQL sessions. Never open a business transaction for transport.
    # If already inside a transaction, retain the claim until the outer commit.
    key = -attempt.pk
    nested = connection.in_atomic_block
    lock = "pg_advisory_xact_lock" if nested else "pg_advisory_lock"
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT pg_try_advisory_xact_lock(%s::bigint)"
            if nested
            else "SELECT pg_try_advisory_lock(%s::bigint)",
            [key],
        )
        claimed = cursor.fetchone()[0]
        if not claimed:
            cursor.execute(f"SELECT {lock}(%s::bigint)", [key])
        try:
            return _verify_claimed(PaymentAttempt.objects.get(pk=attempt.pk), claimed)
        finally:
            if not nested:
                try:
                    cursor.execute("SELECT pg_advisory_unlock(%s::bigint)", [key])
                except DatabaseError:
                    connection.close()
                    raise


def _verify_claimed(attempt, claimed):
    if not claimed:
        return attempt
    if attempt.state in ("verified", "reconcile", "failed", "cancelled"):
        return attempt
    provider = gateway()
    if not matches_provider(attempt, provider) or not attempt.authority:
        raise ShoppingError(_("The payment identifier is invalid."))
    try:
        result = provider.verify(attempt)
    except (OSError, ValueError):
        result = Result("unknown", code="verification_timeout")
    try:
        return _finalize(attempt, result)
    except IntegrityError as exc:
        if (
            getattr(getattr(exc.__cause__, "diag", None), "constraint_name", None)
            != "payment_reference_unique"
        ):
            raise
        return _finalize(attempt, Result("unknown", code="reference_conflict"))


def _finalize(attempt, result):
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
                    and i.variant_id in variants
                    and variants[i.variant_id].stock >= i.quantity
                    for i in items
                )
            )
            if valid:
                from apps.catalog.ledger import record

                for item in items:
                    variant = variants[item.variant_id]
                    record(
                        variant,
                        "sale",
                        variant.stock,
                        variant.stock - item.quantity,
                        source="payment",
                        reason=_("Paid order deduction"),
                        order_id=order.pk,
                        operation=f"order-item:{item.pk}",
                    )
                    variant.stock -= item.quantity
                    variant.save(update_fields=["stock"])
                    reservation = reservations[item.pk]
                    reservation.state = "consumed"
                    reservation.save(update_fields=["state"])
                order.payment = "paid"
                order.save(update_fields=["payment"])
                event = OrderStatusHistory.objects.create(
                    order=order,
                    previous=order.fulfillment,
                    current=order.fulfillment,
                    reason=_("Payment was confirmed and the order was placed successfully."),
                )
                notify(event)
            else:
                attempt.state = "reconcile"
                attempt.failure = "پرداخت تأیید شد؛ تکمیل موجودی امکان‌پذیر نیست."
        attempt.save()
        payment_event(attempt.state)
        return attempt
