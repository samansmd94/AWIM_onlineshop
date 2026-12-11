"""Provider and verification policy shared by downstream workflows."""

from django.conf import settings
from django.db.models import Q

from .models import PaymentAttempt


def verified_attempts(*, order_id, amount):
    attempts = PaymentAttempt.objects.filter(
        order_id=order_id,
        amount=amount,
        currency="IRT",
        state="verified",
        verified_at__isnull=False,
    ).filter(Q(provider="mock", environment="test") | Q(provider="zarinpal", environment="sandbox"))
    return attempts if settings.PAYMENT_ALLOW_MOCK else attempts.none()
