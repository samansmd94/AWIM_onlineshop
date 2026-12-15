import uuid

from django.conf import settings
from django.db import models
from django.db.models import F, Q


class Order(models.Model):
    class Payment(models.TextChoices):
        PENDING = "pending", "در انتظار پرداخت"
        PAID = "paid", "پرداخت شده"
        FAILED = "failed", "ناموفق"
        REFUNDED = "refunded", "بازپرداخت شده"

    class Fulfillment(models.TextChoices):
        PENDING = "pending", "در انتظار"
        CONFIRMED = "confirmed", "تأیید شده"
        PROCESSING = "processing", "در حال آماده‌سازی"
        SHIPPED = "shipped", "ارسال شده"
        DELIVERED = "delivered", "تحویل داده شده"
        CANCELLED = "cancelled", "لغو شده"
        EXPIRED = "expired", "منقضی شده"

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, verbose_name="مشتری"
    )
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    quote_digest = models.CharField(max_length=64, editable=False)
    customer_snapshot = models.JSONField("اطلاعات مشتری")
    address_snapshot = models.JSONField("نشانی ارسال")
    shipping_snapshot = models.JSONField("اطلاعات ارسال")
    subtotal = models.PositiveBigIntegerField("جمع قیمت کالاها")
    discount = models.PositiveBigIntegerField("تخفیف")
    shipping_fee = models.PositiveBigIntegerField("هزینه ارسال")
    total = models.PositiveBigIntegerField("مبلغ نهایی")
    payment = models.CharField(
        "پرداخت", max_length=12, choices=Payment.choices, default=Payment.PENDING
    )
    fulfillment = models.CharField(
        "وضعیت سفارش", max_length=12, choices=Fulfillment.choices, default=Fulfillment.PENDING
    )
    created_at = models.DateTimeField("تاریخ ثبت", auto_now_add=True)
    expires_at = models.DateTimeField("انقضای رزرو")
    tracking = models.CharField("کد رهگیری", max_length=100, blank=True)
    notes = models.TextField("یادداشت داخلی", blank=True)

    @property
    def reference(self):
        return f"GJ-ORD-{self.pk:06d}"

    def __str__(self):
        return self.reference

    class Meta:
        ordering = ["-pk"]
        verbose_name = "سفارش"
        verbose_name_plural = "سفارش‌ها"
        constraints = [
            models.CheckConstraint(
                condition=Q(
                    subtotal__gte=F("discount"),
                    total=F("subtotal") - F("discount") + F("shipping_fee"),
                ),
                name="order_money_consistent",
            )
        ]


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.PROTECT, related_name="items")
    variant = models.ForeignKey("catalog.Variant", null=True, on_delete=models.SET_NULL)
    historical_variant_id = models.PositiveBigIntegerField(null=True, editable=False)
    snapshot = models.JSONField("مشخصات کالا")
    quantity = models.PositiveIntegerField("تعداد")
    original = models.PositiveBigIntegerField("قیمت اصلی")
    effective = models.PositiveBigIntegerField("قیمت نهایی")
    subtotal = models.PositiveBigIntegerField("جمع")

    @property
    def product_label(self):
        title = self.snapshot.get("title") or "کالای سفارش"
        values = "، ".join(f"{name}: {value}" for name, value in self.snapshot.get("values", []))
        return f"{title} — {values}" if values else title

    def __str__(self):
        return f"{self.product_label} — {self.order.reference}"

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["order", "variant"], name="order_unique_variant"),
            models.CheckConstraint(
                condition=Q(
                    quantity__gt=0,
                    original__gte=F("effective"),
                    subtotal=F("quantity") * F("effective"),
                ),
                name="order_line_consistent",
            ),
        ]
        verbose_name = "کالای سفارش"
        verbose_name_plural = "کالاهای سفارش"


class InventoryReservation(models.Model):
    class State(models.TextChoices):
        ACTIVE = "active", "فعال"
        RELEASED = "released", "آزاد شده"
        EXPIRED = "expired", "منقضی شده"
        CONSUMED = "consumed", "مصرف شده"

    item = models.OneToOneField(OrderItem, on_delete=models.PROTECT, related_name="reservation")
    variant = models.ForeignKey(
        "catalog.Variant", null=True, on_delete=models.SET_NULL, related_name="reservations"
    )
    historical_variant_id = models.PositiveBigIntegerField(null=True, editable=False)
    quantity = models.PositiveIntegerField()
    expires_at = models.DateTimeField()
    state = models.CharField(max_length=12, choices=State.choices, default=State.ACTIVE)

    def __str__(self):
        return str(self.item)

    class Meta:
        indexes = [models.Index(fields=["variant", "state", "expires_at"])]
        constraints = [
            models.CheckConstraint(condition=Q(quantity__gt=0), name="reservation_positive")
        ]
        verbose_name = "رزرو موجودی"
        verbose_name_plural = "رزروهای موجودی"


class OrderStatusHistory(models.Model):
    order = models.ForeignKey(Order, on_delete=models.PROTECT, related_name="history")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True)
    previous = models.CharField(max_length=12)
    current = models.CharField(max_length=12)
    reason = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
