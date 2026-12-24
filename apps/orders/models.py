import uuid

from django.conf import settings
from django.db import models
from django.db.models import F, Q
from django.utils.translation import gettext_lazy as _


class Order(models.Model):
    reference_prefix = models.CharField(max_length=4, default="AWIM", editable=False)

    class Payment(models.TextChoices):
        PENDING = "pending", _("Awaiting payment")
        PAID = "paid", _("Paid")
        FAILED = "failed", _("Failed")
        REFUNDED = "refunded", _("Refunded")

    class Fulfillment(models.TextChoices):
        PENDING = "pending", _("Pending")
        CONFIRMED = "confirmed", _("Confirmed")
        PROCESSING = "processing", _("Processing")
        SHIPPED = "shipped", _("Shipped")
        DELIVERED = "delivered", _("Delivered")
        CANCELLED = "cancelled", _("Cancelled")
        EXPIRED = "expired", _("Expired")

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, verbose_name=_("Customer")
    )
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    quote_digest = models.CharField(max_length=64, editable=False)
    customer_snapshot = models.JSONField(_("Customer information"))
    address_snapshot = models.JSONField(_("Shipping address"))
    shipping_snapshot = models.JSONField(_("Shipping information"))
    subtotal = models.PositiveBigIntegerField(_("Product subtotal"))
    discount = models.PositiveBigIntegerField(_("Discount"))
    shipping_fee = models.PositiveBigIntegerField(_("Shipping cost"))
    total = models.PositiveBigIntegerField(_("Final amount"))
    payment = models.CharField(
        _("Payment"), max_length=12, choices=Payment.choices, default=Payment.PENDING
    )
    fulfillment = models.CharField(
        _("Order status"), max_length=12, choices=Fulfillment.choices, default=Fulfillment.PENDING
    )
    created_at = models.DateTimeField(_("Creation date"), auto_now_add=True)
    expires_at = models.DateTimeField(_("Reservation expiration"))
    tracking = models.CharField(_("Tracking code"), max_length=100, blank=True)
    notes = models.TextField(_("Internal note"), blank=True)

    @property
    def reference(self):
        return f"{self.reference_prefix}-ORD-{self.pk:06d}"

    def __str__(self):
        return self.reference

    class Meta:
        ordering = ["-pk"]
        verbose_name = _("Order")
        verbose_name_plural = _("Orders")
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
    snapshot = models.JSONField(_("Item specifications"))
    quantity = models.PositiveIntegerField(_("Quantity"))
    original = models.PositiveBigIntegerField(_("Original price"))
    effective = models.PositiveBigIntegerField(_("Final price"))
    subtotal = models.PositiveBigIntegerField(_("Total"))

    @property
    def product_label(self):
        title = self.snapshot.get("title") or _("Order item")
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
        verbose_name = _("Order item")
        verbose_name_plural = _("Order items")


class InventoryReservation(models.Model):
    class State(models.TextChoices):
        ACTIVE = "active", _("Active")
        RELEASED = "released", _("Released")
        EXPIRED = "expired", _("Expired")
        CONSUMED = "consumed", _("Consumed")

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
        verbose_name = _("Inventory reservation")
        verbose_name_plural = _("Inventory reservations")


class OrderStatusHistory(models.Model):
    order = models.ForeignKey(Order, on_delete=models.PROTECT, related_name="history")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True)
    previous = models.CharField(max_length=12)
    current = models.CharField(max_length=12)
    reason = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)


class OperationalEvent(models.Model):
    class Kind(models.TextChoices):
        NOTE = "note", _("Internal support note")
        CARRIER = "carrier", _("Shipping provider")
        RETURN = "return", _("Return request")
        CANCEL = "cancel", _("Cancellation request")
        REFUND = "refund", _("Refund review")
        APPROVE = "approve", _("Review approved")
        REJECT = "reject", _("Review rejected")
        SIMULATED = "simulated", _("Simulated notification")
        CHECK = "check", _("Payment verification review")

    order = models.ForeignKey(Order, on_delete=models.PROTECT, verbose_name=_("Order"))
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        on_delete=models.PROTECT,
        verbose_name=_("Staff member"),
    )
    kind = models.CharField(_("Operation"), max_length=16, choices=Kind)
    note = models.CharField(_("Internal note"), max_length=500)
    payment_reference = models.CharField(_("Gateway identifier"), max_length=100, blank=True)
    request = models.OneToOneField(
        "self",
        null=True,
        on_delete=models.PROTECT,
        related_name="decision",
        verbose_name=_("Request"),
    )
    key = models.CharField(max_length=100, unique=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(_("Time created"), auto_now_add=True)

    class Meta:
        ordering = ("-pk",)
        verbose_name = _("Order operation")
        verbose_name_plural = _("Order operations")
        default_permissions = ("view", "add")
        permissions = [
            ("decide_request", "Review return and refund requests"),
            ("recheck_payment", "Recheck simulated payments"),
        ]

    def __str__(self):
        return f"{self.order.reference} · {self.get_kind_display()}"
