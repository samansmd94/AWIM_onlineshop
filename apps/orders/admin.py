from django.contrib import admin, messages
from django.db.models import Exists, OuterRef
from django.utils import timezone
from django.utils.html import format_html_join

from apps.cart.services import ShoppingError
from apps.catalog.templatetags.storefront import fa_number, toman
from apps.payments.evidence import verified_attempts

from .dates import jalali_datetime
from .models import InventoryReservation, Order, OrderItem, OrderStatusHistory
from .services import advance_fulfillment, release


class ReadOnlyInline(admin.TabularInline):
    extra = 0
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False

    def get_readonly_fields(self, request, obj=None):
        return [f.name for f in self.model._meta.fields]


def money(value):
    return f"{toman(value)} تومان"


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
        return "منقضی شده (در انتظار آزادسازی)"
    return reservation.get_state_display()


class Items(ReadOnlyInline):
    model = OrderItem
    verbose_name_plural = "اقلام سفارش"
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

    @admin.display(description="مشخصات کالا")
    def product_info(self, obj):
        return snapshot(obj.snapshot, (("title", "عنوان"), ("sku", "کد کالا"), ("values", "تنوع")))

    @admin.display(description="تعداد")
    def units(self, obj):
        return fa_number(obj.quantity)

    @admin.display(description="قیمت اصلی")
    def original_price(self, obj):
        return money(obj.original)

    @admin.display(description="تخفیف واحد")
    def discount_price(self, obj):
        return money(obj.original - obj.effective)

    @admin.display(description="قیمت نهایی واحد")
    def effective_price(self, obj):
        return money(obj.effective)

    @admin.display(description="جمع")
    def line_total(self, obj):
        return money(obj.subtotal)

    @admin.display(description="رزرو موجودی")
    def reservation_info(self, obj):
        r = obj.reservation
        return (
            f"{reservation_state(r)} — {fa_number(r.quantity)} — "
            f"ثبت: {jalali_datetime(obj.order.created_at)} — "
            f"انقضا: {jalali_datetime(r.expires_at)}"
        )


class History(ReadOnlyInline):
    model = OrderStatusHistory
    verbose_name_plural = "تاریخچه وضعیت سفارش"
    fields = ("actor", "transition", "reason", "date_display")
    readonly_fields = fields

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("actor")

    def get_readonly_fields(self, request, obj=None):
        return self.fields

    @admin.display(description="تغییر وضعیت")
    def transition(self, obj):
        labels = dict(Order.Fulfillment.choices)
        return f"{labels.get(obj.previous, '—')} ← {labels.get(obj.current, '—')}"

    @admin.display(description="تاریخ")
    def date_display(self, obj):
        return jalali_datetime(obj.created_at)


class ReservationFilter(admin.SimpleListFilter):
    title = "رزرو فعال"
    parameter_name = "active_reservation"

    def lookups(self, request, model_admin):
        return (("yes", "دارد"), ("no", "ندارد"))

    def queryset(self, request, queryset):
        if self.value() in ("yes", "no"):
            return queryset.filter(has_active_reservation=self.value() == "yes")
        return queryset


class PaymentQueueFilter(admin.SimpleListFilter):
    title = "صف پرداخت"
    parameter_name = "payment_queue"

    def lookups(self, request, model_admin):
        return (
            ("ready", "آماده تأیید سفارش"),
            ("unknown", "در انتظار بررسی پرداخت"),
            ("reconcile", "نیازمند تطبیق پرداخت"),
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
        ("اطلاعات سفارش", {"fields": ("reference_display", "date_display")}),
        ("اطلاعات مشتری", {"fields": ("customer_info",)}),
        ("آدرس ارسال", {"fields": ("delivery_info",)}),
        (
            "اطلاعات مالی",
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
        ("رزرو موجودی", {"fields": ("reservation_active", "expiration_display")}),
        ("وضعیت پرداخت و ارسال", {"fields": ("payment", "fulfillment", "tracking")}),
        ("یادداشت‌های مدیریتی", {"fields": ("notes",)}),
    )

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .annotate(
                has_active_reservation=Exists(
                    InventoryReservation.objects.filter(
                        item__order_id=OuterRef("pk"), state="active", expires_at__gt=timezone.now()
                    )
                )
            )
        )

    def get_search_results(self, request, queryset, search_term):
        if search_term.upper().startswith("GJ-ORD-"):
            reference = search_term[7:].translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789"))
            if reference.isascii() and reference.isdecimal() and len(reference) <= 18:
                return queryset.filter(pk=int(reference)), False
            return queryset.none(), False
        return super().get_search_results(request, queryset, search_term)

    @admin.display(description="شماره سفارش", ordering="pk")
    def reference_display(self, obj):
        return fa_number(obj.reference)

    @admin.display(description="شناسه مشتری", ordering="customer_id")
    def customer_identifier(self, obj):
        return fa_number(obj.customer_id)

    @admin.display(description="تاریخ ثبت", ordering="created_at")
    def date_display(self, obj):
        return jalali_datetime(obj.created_at)

    @admin.display(description="اطلاعات مشتری")
    def customer_info(self, obj):
        return snapshot(
            obj.customer_snapshot,
            (
                ("first_name", "نام"),
                ("last_name", "نام خانوادگی"),
                ("mobile", "شماره همراه تأیید شده"),
                ("email", "ایمیل"),
            ),
        )

    @admin.display(description="نشانی ارسال")
    def delivery_info(self, obj):
        return snapshot(
            obj.address_snapshot,
            (
                ("recipient", "گیرنده"),
                ("mobile", "همراه"),
                ("province", "استان"),
                ("city", "شهر"),
                ("street", "نشانی"),
                ("postal_code", "کد پستی"),
            ),
        )

    @admin.display(description="جمع اولیه")
    def original_subtotal(self, obj):
        return money(obj.subtotal)

    @admin.display(description="تخفیف")
    def discount_display(self, obj):
        return money(obj.discount)

    @admin.display(description="جمع پس از تخفیف")
    def effective_subtotal(self, obj):
        return money(obj.subtotal - obj.discount)

    @admin.display(description="هزینه ارسال")
    def shipping_display(self, obj):
        return money(obj.shipping_fee)

    @admin.display(description="اطلاعات ارسال")
    def shipping_info(self, obj):
        data = obj.shipping_snapshot
        return snapshot(
            {
                "estimate": data.get("estimate"),
                "rate_type": {"cityrate": "شهر", "provincerate": "استان"}.get(
                    data.get("rate_type"), "—"
                ),
                "configured_fee": money(data.get("configured_fee")),
                "free_threshold": money(data["free_threshold"])
                if data.get("free_threshold") is not None
                else "—",
            },
            (
                ("estimate", "زمان تقریبی"),
                ("rate_type", "نوع تعرفه"),
                ("configured_fee", "تعرفه"),
                ("free_threshold", "آستانه ارسال رایگان"),
            ),
        )

    @admin.display(description="مبلغ نهایی", ordering="total")
    def payable(self, obj):
        return money(obj.total)

    @admin.display(description="رزرو فعال", boolean=True)
    def reservation_active(self, obj):
        return obj.has_active_reservation

    @admin.display(description="انقضای رزرو")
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

    @admin.action(permissions=["change"], description="لغو سفارش‌های پرداخت نشده")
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

    @admin.action(permissions=["change"], description="تأیید سفارش پرداخت‌شده")
    def confirm_paid(self, request, queryset):
        self._advance(request, queryset, "confirmed")

    @admin.action(permissions=["change"], description="آماده‌سازی سفارش")
    def process_paid(self, request, queryset):
        self._advance(request, queryset, "processing")

    @admin.action(permissions=["change"], description="ثبت ارسال")
    def ship_paid(self, request, queryset):
        self._advance(request, queryset, "shipped")

    @admin.action(permissions=["change"], description="ثبت تحویل")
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

    @admin.display(description="کالای رزروشده")
    def reserved_product(self, obj):
        return fa_number(str(obj))

    @admin.display(description="تعداد", ordering="quantity")
    def reserved_quantity(self, obj):
        return fa_number(obj.quantity)

    @admin.display(description="وضعیت رزرو")
    def effective_state(self, obj):
        return reservation_state(obj)

    @admin.display(description="تاریخ ثبت")
    def created_display(self, obj):
        return jalali_datetime(obj.item.order.created_at)

    @admin.display(description="انقضا")
    def expires_display(self, obj):
        return jalali_datetime(obj.expires_at)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
