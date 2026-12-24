from django.contrib import admin, messages
from django.db.models import Exists, OuterRef
from django.utils import timezone
from django.utils.html import format_html_join
from django.utils.translation import gettext, gettext_lazy

from apps.cart.services import ShoppingError
from apps.catalog.templatetags.storefront import fa_number, toman
from apps.payments.evidence import verified_attempts

from .dates import jalali_datetime
from .models import InventoryReservation, Order, OrderItem, OrderStatusHistory
from .services import advance_fulfillment, held, release


class ReadOnlyInline(admin.TabularInline):
    extra = 0
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False

    def get_readonly_fields(self, request, obj=None):
        return [f.name for f in self.model._meta.fields]


def money(value):
    return gettext("%(price)s Toman") % {"price": toman(value)}


def snapshot(data, labels):
    return format_html_join(
        "",
        "<div><strong>{}</strong>: {}</div>",
        ((label, data.get(key) or "—") for key, label in labels),
    )


def reservation_state(reservation):
    if (
        reservation.state == InventoryReservation.State.ACTIVE
        and reservation.expires_at <= timezone.now()
    ):
        return gettext_lazy("Expired (awaiting release)")
    return reservation.get_state_display()


class Items(ReadOnlyInline):
    model = OrderItem
    verbose_name_plural = gettext_lazy("Order line items")
    fields = (
        "product_info",
        "units",
        "original_price",
        "discount_price",
        "effective_price",
        "line_total",
        "reservation_info",
    )
    readonly_fields = fields

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("reservation", "order")

    def get_readonly_fields(self, request, obj=None):
        return self.fields

    @admin.display(description=gettext_lazy("Item specifications"))
    def product_info(self, obj):
        return snapshot(
            obj.snapshot,
            (
                ("title", gettext_lazy("Title")),
                ("sku", gettext_lazy("Item code")),
                ("values", gettext_lazy("Variant")),
            ),
        )

    @admin.display(description=gettext_lazy("Quantity"))
    def units(self, obj):
        return fa_number(obj.quantity)

    @admin.display(description=gettext_lazy("Original price"))
    def original_price(self, obj):
        return money(obj.original)

    @admin.display(description=gettext_lazy("Unit discount"))
    def discount_price(self, obj):
        return money(obj.original - obj.effective)

    @admin.display(description=gettext_lazy("Final unit price"))
    def effective_price(self, obj):
        return money(obj.effective)

    @admin.display(description=gettext_lazy("Total"))
    def line_total(self, obj):
        return money(obj.subtotal)

    @admin.display(description=gettext_lazy("Inventory reservation"))
    def reservation_info(self, obj):
        r = obj.reservation
        return gettext(
            "%(state)s \u2014 %(quantity)s \u2014 Created: %(created)s \u2014 Expires: %(expires)s"
        ) % {
            "state": reservation_state(r),
            "quantity": fa_number(r.quantity),
            "created": jalali_datetime(obj.order.created_at),
            "expires": jalali_datetime(r.expires_at),
        }


class History(ReadOnlyInline):
    model = OrderStatusHistory
    verbose_name_plural = gettext_lazy("Order status history")
    fields = ("actor", "transition", "reason", "date_display")
    readonly_fields = fields

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("actor")

    def get_readonly_fields(self, request, obj=None):
        return self.fields

    @admin.display(description=gettext_lazy("Status change"))
    def transition(self, obj):
        labels = dict(Order.Fulfillment.choices)
        return f"{labels.get(obj.previous, '—')} ← {labels.get(obj.current, '—')}"

    @admin.display(description=gettext_lazy("Date"))
    def date_display(self, obj):
        return jalali_datetime(obj.created_at)


class ReservationFilter(admin.SimpleListFilter):
    title = gettext_lazy("Active reservation")
    parameter_name = "active_reservation"

    def lookups(self, request, model_admin):
        return (("yes", gettext_lazy("Yes")), ("no", gettext_lazy("No")))

    def queryset(self, request, queryset):
        if self.value() in ("yes", "no"):
            return queryset.filter(has_active_reservation=self.value() == "yes")
        return queryset


class PaymentQueueFilter(admin.SimpleListFilter):
    title = gettext_lazy("Payment queue")
    parameter_name = "payment_queue"

    def lookups(self, request, model_admin):
        return (
            ("ready", gettext_lazy("Ready for order confirmation")),
            ("unknown", gettext_lazy("Awaiting payment review")),
            ("reconcile", gettext_lazy("Payment reconciliation required")),
        )

    def queryset(self, request, queryset):
        if self.value() == "ready":
            return queryset.filter(payment="paid", fulfillment="pending").filter(
                Exists(verified_attempts(order_id=OuterRef("pk"), amount=OuterRef("total"))),
                Exists(OrderItem.objects.filter(order_id=OuterRef("pk"))),
                ~Exists(
                    OrderItem.objects.filter(order_id=OuterRef("pk")).exclude(
                        reservation__state="consumed"
                    )
                ),
            )
        if self.value() == "unknown":
            return queryset.filter(
                payments__state__in=["requesting", "ready", "unknown"]
            ).distinct()
        if self.value() == "reconcile":
            return queryset.filter(payments__state="reconcile").distinct()
        return queryset


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "reference_display",
        "customer_identifier",
        "date_display",
        "payable",
        "payment",
        "fulfillment",
        "reservation_active",
    )
    list_filter = ("payment", "fulfillment", ReservationFilter, PaymentQueueFilter)
    search_fields = ("customer__mobile", "=id")
    inlines = (Items, History)
    actions = ("cancel_pending", "confirm_paid", "process_paid", "ship_paid", "deliver_paid")
    fieldsets = (
        (gettext_lazy("Order information"), {"fields": ("reference_display", "date_display")}),
        (gettext_lazy("Customer information"), {"fields": ("customer_info",)}),
        (gettext_lazy("Shipping address label"), {"fields": ("delivery_info",)}),
        (
            gettext_lazy("Financial information"),
            {
                "fields": (
                    "original_subtotal",
                    "discount_display",
                    "effective_subtotal",
                    "shipping_display",
                    "payable",
                    "shipping_info",
                )
            },
        ),
        (
            gettext_lazy("Inventory reservation"),
            {"fields": ("reservation_active", "expiration_display")},
        ),
        (
            gettext_lazy("Payment and shipping status"),
            {"fields": ("payment", "fulfillment", "tracking")},
        ),
        (gettext_lazy("Management notes"), {"fields": ("notes",)}),
    )

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .annotate(
                has_active_reservation=Exists(
                    InventoryReservation.objects.filter(
                        held(timezone.now()), item__order_id=OuterRef("pk"), state="active"
                    )
                )
            )
        )

    def get_search_results(self, request, queryset, search_term):
        if search_term.upper().startswith(("GJ-ORD-", "AWIM-ORD-")):
            reference = search_term.split("-", 2)[2].translate(
                str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
            )
            if reference.isascii() and reference.isdecimal() and len(reference) <= 18:
                return queryset.filter(pk=int(reference)), False
            return queryset.none(), False
        return super().get_search_results(request, queryset, search_term)

    @admin.display(description=gettext_lazy("Order number"), ordering="pk")
    def reference_display(self, obj):
        return fa_number(obj.reference)

    @admin.display(description=gettext_lazy("Customer identifier"), ordering="customer_id")
    def customer_identifier(self, obj):
        return fa_number(obj.customer_id)

    @admin.display(description=gettext_lazy("Creation date"), ordering="created_at")
    def date_display(self, obj):
        return jalali_datetime(obj.created_at)

    @admin.display(description=gettext_lazy("Customer information"))
    def customer_info(self, obj):
        return snapshot(
            obj.customer_snapshot,
            (
                ("first_name", gettext_lazy("Name")),
                ("last_name", gettext_lazy("Last name")),
                ("mobile", gettext_lazy("Verified mobile number label")),
                ("email", gettext_lazy("Email")),
            ),
        )

    @admin.display(description=gettext_lazy("Shipping address"))
    def delivery_info(self, obj):
        return snapshot(
            obj.address_snapshot,
            (
                ("recipient", gettext_lazy("Recipient")),
                ("mobile", gettext_lazy("Mobile phone")),
                ("province", gettext_lazy("Province")),
                ("city", gettext_lazy("City")),
                ("street", gettext_lazy("Address")),
                ("postal_code", gettext_lazy("Postal code")),
            ),
        )

    @admin.display(description=gettext_lazy("Initial subtotal"))
    def original_subtotal(self, obj):
        return money(obj.subtotal)

    @admin.display(description=gettext_lazy("Discount"))
    def discount_display(self, obj):
        return money(obj.discount)

    @admin.display(description=gettext_lazy("Subtotal after discount"))
    def effective_subtotal(self, obj):
        return money(obj.subtotal - obj.discount)

    @admin.display(description=gettext_lazy("Shipping cost"))
    def shipping_display(self, obj):
        return money(obj.shipping_fee)

    @admin.display(description=gettext_lazy("Shipping information"))
    def shipping_info(self, obj):
        data = obj.shipping_snapshot
        return snapshot(
            {
                "estimate": data.get("estimate"),
                "rate_type": {
                    "cityrate": gettext_lazy("City"),
                    "provincerate": gettext_lazy("Province"),
                }.get(data.get("rate_type"), "—"),
                "configured_fee": money(data.get("configured_fee")),
                "free_threshold": money(data["free_threshold"])
                if data.get("free_threshold") is not None
                else "—",
            },
            (
                ("estimate", gettext_lazy("Estimated time")),
                ("rate_type", gettext_lazy("Rate type")),
                ("configured_fee", gettext_lazy("Rate")),
                ("free_threshold", gettext_lazy("Free shipping threshold label")),
            ),
        )

    @admin.display(description=gettext_lazy("Final amount"), ordering="total")
    def payable(self, obj):
        return money(obj.total)

    @admin.display(description=gettext_lazy("Active reservation"), boolean=True)
    def reservation_active(self, obj):
        return obj.has_active_reservation

    @admin.display(description=gettext_lazy("Reservation expiration"))
    def expiration_display(self, obj):
        return jalali_datetime(obj.expires_at)

    def get_readonly_fields(self, request, obj=None):
        return [f.name for f in self.model._meta.fields if f.name not in {"notes", "tracking"}] + [
            name
            for _, section in self.fieldsets
            for name in section["fields"]
            if name not in {"notes", "tracking", "payment", "fulfillment", "shipping_snapshot"}
        ]

    def save_model(self, request, obj, form, change):
        obj.save(update_fields=["notes", "tracking"])

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.action(permissions=["change"], description=gettext_lazy("Cancel unpaid orders"))
    def cancel_pending(self, request, queryset):
        for order in queryset:
            try:
                release(order.pk, request.user)
            except ShoppingError as exc:
                self.message_user(request, str(exc), level=messages.ERROR)

    def _advance(self, request, queryset, target):
        for order in queryset:
            try:
                advance_fulfillment(order.pk, request.user, target)
            except ShoppingError as exc:
                self.message_user(request, str(exc), level=messages.ERROR)

    @admin.action(permissions=["change"], description=gettext_lazy("Confirm paid order"))
    def confirm_paid(self, request, queryset):
        self._advance(request, queryset, "confirmed")

    @admin.action(permissions=["change"], description=gettext_lazy("Prepare order"))
    def process_paid(self, request, queryset):
        self._advance(request, queryset, "processing")

    @admin.action(permissions=["change"], description=gettext_lazy("Record shipment"))
    def ship_paid(self, request, queryset):
        self._advance(request, queryset, "shipped")

    @admin.action(permissions=["change"], description=gettext_lazy("Record delivery"))
    def deliver_paid(self, request, queryset):
        self._advance(request, queryset, "delivered")


@admin.register(InventoryReservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = (
        "reserved_product",
        "reserved_quantity",
        "effective_state",
        "created_display",
        "expires_display",
    )
    list_select_related = ("item__order", "variant")
    fields = (
        "item",
        "variant",
        "quantity",
        "effective_state",
        "created_display",
        "expires_display",
    )
    readonly_fields = fields

    @admin.display(description=gettext_lazy("Reserved item"))
    def reserved_product(self, obj):
        return fa_number(str(obj))

    @admin.display(description=gettext_lazy("Quantity"), ordering="quantity")
    def reserved_quantity(self, obj):
        return fa_number(obj.quantity)

    @admin.display(description=gettext_lazy("Reservation status"))
    def effective_state(self, obj):
        return reservation_state(obj)

    @admin.display(description=gettext_lazy("Creation date"))
    def created_display(self, obj):
        return jalali_datetime(obj.item.order.created_at)

    @admin.display(description=gettext_lazy("Expiration"))
    def expires_display(self, obj):
        return jalali_datetime(obj.expires_at)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
