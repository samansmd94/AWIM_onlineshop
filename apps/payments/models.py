import uuid

from django.db import models
from django.db.models import Q


class PaymentAttempt(models.Model):
    class State(models.TextChoices):
        REQUESTING = "requesting", "در حال درخواست"
        READY = "ready", "آماده پرداخت"
        UNKNOWN = "unknown", "در انتظار بررسی"
        FAILED = "failed", "ناموفق"
        CANCELLED = "cancelled", "لغو شده"
        VERIFIED = "verified", "تأیید شده"
        RECONCILE = "reconcile", "نیازمند بررسی"

    order = models.ForeignKey("orders.Order", on_delete=models.PROTECT, related_name="payments")
    identifier = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    provider = models.CharField("درگاه", max_length=20, default="mock")
    environment = models.CharField("محیط", max_length=20, default="test")
    amount = models.PositiveBigIntegerField("مبلغ (تومان)")
    currency = models.CharField("واحد پول", max_length=3, default="IRT")
    authority = models.CharField("شناسه درگاه", max_length=100, null=True, blank=True)
    reference = models.CharField("شماره پیگیری", max_length=100, null=True, blank=True)
    state = models.CharField(
        "وضعیت", max_length=20, choices=State.choices, default=State.REQUESTING
    )
    created_at = models.DateTimeField("زمان درخواست", auto_now_add=True)
    verified_at = models.DateTimeField("زمان تأیید", null=True)
    response_code = models.CharField("کد پاسخ", max_length=40, blank=True)
    failure = models.CharField("شرح وضعیت", max_length=200, blank=True)

    def __str__(self):
        return f"{self.order.reference} — {self.get_state_display()}"

    class Meta:
        verbose_name = "تلاش پرداخت"
        verbose_name_plural = "تلاش‌های پرداخت"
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
