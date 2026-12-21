"""Provider and verification policy shared by downstream workflows."""

from django.conf import settings
from django.db.models import Q

from .models import PaymentAttempt


def verified_attempts(*, order_id, amount):
    commercial = Q(
        provider="zarinpal",
        environment="production",
        response_code__in=("100", "101"),
        merchant_fingerprint__regex=r"^[0-9a-f]{64}$",
        authority__regex=r"^A[A-Za-z0-9]{35}$",
        reference__regex=r"^[1-9][0-9]*$",
    )
    if settings.PAYMENT_ALLOW_MOCK:
        commercial |= Q(provider="mock", environment="test") | Q(
            provider="zarinpal", environment="sandbox"
        )
    return PaymentAttempt.objects.filter(
        order_id=order_id,
        amount=amount,
        currency="IRT",
        state="verified",
        verified_at__isnull=False,
    ).filter(commercial)
