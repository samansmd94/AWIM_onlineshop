from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from django import forms
from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Count, Exists, F, OuterRef, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from django.views.decorators.http import require_http_methods

from apps.cart.services import ShoppingError
from apps.catalog.bilingual import missing_english
from apps.catalog.models import Product, Variant
from apps.payments.evidence import verified_attempts
from apps.payments.gateway import configured_provider
from apps.payments.models import PaymentAttempt
from apps.payments.services import recover_mock, verify
from apps.reviews.models import ReviewRevision

from .dates import jalali_datetime
from .models import OperationalEvent, Order, OrderItem
from .services import with_reserved

TEHRAN = ZoneInfo("Asia/Tehran")
REQUESTS = ("return", "cancel", "refund")
OPEN = ("unknown", "requesting", "ready", "reconcile")


class Dates(forms.Form):
    start = forms.DateField(
        label=gettext_lazy("From date"),
        widget=forms.DateInput(attrs={"type": "date"}),
        required=False,
    )
    end = forms.DateField(
        label=gettext_lazy("Through date"),
        widget=forms.DateInput(attrs={"type": "date"}),
        required=False,
    )

    def clean(self):
        values = super().clean()
        if values.get("end") and (
            values["end"].year >= 9999 or values.get("start") and values["start"] > values["end"]
        ):
            raise forms.ValidationError(_("Invalid date range."))
        return values


def report(start=None, end=None):
    evidence = verified_attempts(order_id=OuterRef("pk"), amount=OuterRef("total")).filter(
        provider="zarinpal", environment="production"
    )
    if start:
        evidence = evidence.filter(verified_at__gte=datetime.combine(start, time.min, TEHRAN))
    if end:
        evidence = evidence.filter(
            verified_at__lt=datetime.combine(end + timedelta(days=1), time.min, TEHRAN)
        )
    paid = Order.objects.filter(Exists(evidence), payment="paid")
    lines = OrderItem.objects.filter(order__in=paid)
    return dict(
        sales=paid.aggregate(
            count=Count("pk"),
            total=Sum("total", default=0),
            shipping=Sum("shipping_fee", default=0),
        ),
        products=lines.values("snapshot__product", "snapshot__title")
        .annotate(units=Sum("quantity"))
        .order_by("-units", "snapshot__product")[:20],
        categories=lines.values("variant__product__primary_category__name")
        .annotate(units=Sum("quantity"))
        .order_by("-units")[:20],
    )


def dashboard(request):
    user = request.user
    if not user.has_perms(["orders.view_order", "payments.view_paymentattempt"]):
        raise PermissionDenied
    dates = Dates(request.GET)
    context = {
        **admin.site.each_context(request),
        "title": _("Store operations"),
        "dates": dates,
        "now": jalali_datetime(timezone.now()),
    }
    if dates.is_valid():
        context.update(report(**dates.cleaned_data))
    counts = {
        r["fulfillment"]: r["count"]
        for r in Order.objects.values("fulfillment").annotate(count=Count("pk"))
    }
    attempts = (
        PaymentAttempt.objects.filter(state__in=OPEN).select_related("order").order_by("created_at")
    )
    context.update(
        statuses=[(label, counts.get(code, 0)) for code, label in Order.Fulfillment.choices],
        pending=Order.objects.filter(
            payment="paid", fulfillment__in=["pending", "confirmed", "processing"]
        ).count(),
        unresolved=attempts.count(),
        attempts=attempts[:30],
    )
    if user.has_perms(["catalog.view_product", "catalog.view_variant"]):
        stock = with_reserved(Variant.objects.filter(active=True)).annotate(
            free=F("stock") - F("reserved_count")
        )
        context.update(
            stock=stock.aggregate(
                available=Sum("free", default=0),
                low=Count("pk", filter=Q(free__gt=0, free__lte=F("low_stock_threshold"))),
                out=Count("pk", filter=Q(free__lte=0)),
            ),
            drafts=Product.objects.filter(status="draft").count(),
            missing=Product.objects.filter(missing_english()).count(),
            incomplete=Product.objects.filter(Q(images=None) | Q(variants=None)).distinct().count(),
        )
    if user.has_perm("reviews.view_review"):
        context["reviews"] = ReviewRevision.objects.filter(state="pending").count()
    return render(request, "admin/orders/operations.html", context)


class Note(forms.Form):
    kind = forms.ChoiceField(
        label=gettext_lazy("Operation"),
        choices=[
            choice
            for choice in OperationalEvent.Kind.choices
            if choice[0] in ("note", "carrier", *REQUESTS)
        ],
    )
    note = forms.CharField(label=gettext_lazy("Internal note"), max_length=500)


@require_http_methods(["GET", "POST"])
def desk(request, pk):
    user = request.user
    if not user.has_perms(
        ["orders.view_order", "orders.view_operationalevent", "payments.view_paymentattempt"]
    ):
        raise PermissionDenied
    order = get_object_or_404(Order, pk=pk)
    form = Note(request.POST if request.method == "POST" else None)
    if request.method == "POST":
        if not user.has_perms(["orders.change_order", "orders.add_operationalevent"]):
            raise PermissionDenied
        action = request.POST.get("action", "note")
        if action == "verify":
            if (
                not user.has_perm("orders.recheck_payment")
                or request.POST.get("confirm") != "yes"
                or configured_provider() != ("mock", "test")
            ):
                raise PermissionDenied
            attempt = get_object_or_404(
                order.payments,
                pk=identifier(request),
                provider="mock",
                environment="test",
                state__in=OPEN[:-1],
            )
            try:
                with transaction.atomic():
                    result = verify(attempt) if attempt.authority else recover_mock(attempt)
                    OperationalEvent.objects.create(
                        order=order,
                        actor=user,
                        kind="check",
                        note=str(result.get_state_display()),
                        payment_reference=str(attempt.identifier),
                    )
            except (ShoppingError, ValueError):
                messages.error(request, _("Verification unavailable."))
            else:
                messages.info(request, result.get_state_display())
            return redirect("order-desk", pk=pk)
        if action in ("approve", "reject"):
            reason = request.POST.get("reason", "").strip()
            if not user.has_perm("orders.decide_request") or not 0 < len(reason) <= 500:
                raise PermissionDenied
            with transaction.atomic():
                event = get_object_or_404(
                    OperationalEvent.objects.select_for_update(),
                    pk=identifier(request),
                    order=order,
                    kind__in=REQUESTS,
                )
                if not OperationalEvent.objects.filter(request=event).exists():
                    OperationalEvent.objects.create(
                        order=order,
                        actor=user,
                        kind=action,
                        note=reason,
                        request=event,
                        payment_reference=event.payment_reference,
                    )
            return redirect("order-desk", pk=pk)
        if form.is_valid():
            ref = (
                order.payments.filter(state="verified").values_list("identifier", flat=True).first()
            )
            if form.cleaned_data["kind"] == "refund" and not ref:
                form.add_error("kind", _("No verified payment for refund review."))
            else:
                OperationalEvent.objects.create(
                    order=order, actor=user, payment_reference=str(ref or ""), **form.cleaned_data
                )
                return redirect("order-desk", pk=pk)
    events = OperationalEvent.objects.filter(order=order).select_related("decision")
    return render(
        request,
        "admin/orders/desk.html",
        {
            **admin.site.each_context(request),
            "title": order.reference,
            "order": order,
            "form": form,
            "events": [
                (
                    e,
                    jalali_datetime(e.created_at),
                    e.kind in REQUESTS and not hasattr(e, "decision"),
                )
                for e in events
            ],
        },
    )


def identifier(request):
    value = request.POST.get("id", "")
    if not value.isascii() or not value.isdecimal() or len(value) > 18:
        raise PermissionDenied
    return int(value)
