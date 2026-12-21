import uuid

from django.db import models
from django.db.models import Q
from django.utils.translation import gettext_lazy as _


class PaymentAttempt(models.Model):
    class State(models.TextChoices):
        REQUESTING = "requesting", _("Request in progress")
        READY = "ready", _("Ready for payment")
        UNKNOWN = "unknown", _("Pending review")
        FAILED = "failed", _("Failed")
        CANCELLED = "cancelled", _("Cancelled")
        VERIFIED = "verified", _("Confirmed")
        RECONCILE = "reconcile", _("Requires review")

    order = models.ForeignKey("orders.Order", on_delete=models.PROTECT, related_name="payments")
    identifier = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    provider = models.CharField(_("Gateway"), max_length=20, default="mock")
    environment = models.CharField(_("Environment"), max_length=20, default="test")
    merchant_fingerprint = models.CharField(max_length=64, blank=True, default="", editable=False)
    amount = models.PositiveBigIntegerField(_("Amount (Toman)"))
    currency = models.CharField(_("Currency"), max_length=3, default="IRT")
    authority = models.CharField(_("Gateway identifier"), max_length=100, null=True, blank=True)
    reference = models.CharField(_("Tracking number"), max_length=100, null=True, blank=True)
    state = models.CharField(
        _("Status"), max_length=20, choices=State.choices, default=State.REQUESTING
    )
    created_at = models.DateTimeField(_("Request time"), auto_now_add=True)
    verified_at = models.DateTimeField(_("Approval time"), null=True)
    response_code = models.CharField(_("Response code"), max_length=40, blank=True)
    failure = models.CharField(_("Status description"), max_length=200, blank=True)

    def __str__(self):
        return f"{self.order.reference} — {self.get_state_display()}"

    class Meta:
        verbose_name = _("Payment attempt")
        verbose_name_plural = _("Payment attempts")
        constraints = [
            models.UniqueConstraint(
                fields=["provider", "environment", "authority"], name="payment_authority_unique"
            ),
            models.UniqueConstraint(
                fields=["provider", "environment", "reference"], name="payment_reference_unique"
            ),
            models.UniqueConstraint(
                fields=["order"],
                condition=Q(state__in=["requesting", "ready", "unknown", "verified", "reconcile"]),
                name="payment_one_blocking_attempt",
            ),
            models.CheckConstraint(condition=Q(amount__gt=0), name="payment_positive_amount"),
        ]


class MockReceipt(models.Model):
    attempt = models.OneToOneField(PaymentAttempt, on_delete=models.PROTECT)
    outcome = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)
