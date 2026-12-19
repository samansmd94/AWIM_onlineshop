from django.conf import settings
from django.contrib import messages
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from apps.accounts.views import customer_required
from apps.cart.services import ShoppingError
from apps.orders.models import Order

from .gateway import gateway
from .models import MockReceipt, PaymentAttempt
from .services import initiate, verify


@customer_required
@require_POST
def start(request, pk):
    order = get_object_or_404(Order, pk=pk, customer=request.customer_identity)
    try:
        attempt = initiate(order.pk, request.customer_identity)
    except (ShoppingError, ValueError):
        messages.error(request, _("Payment is currently unavailable."))
        return redirect("orders:detail", pk=pk)
    if attempt.provider == "zarinpal":
        if attempt.state == "ready" and attempt.authority:
            return redirect(gateway().redirect_url(attempt.authority))
        return redirect("orders:detail", pk=pk)
    return redirect("payments:mock", identifier=attempt.identifier)


@customer_required
@require_http_methods(["GET", "POST"])
def mock(request, identifier):
    if settings.PAYMENT_MODE != "mock" or not settings.PAYMENT_ALLOW_MOCK:
        raise Http404
    attempt = get_object_or_404(
        PaymentAttempt,
        identifier=identifier,
        order__customer=request.customer_identity,
        provider="mock",
        environment="test",
    )
    if request.method == "POST" and attempt.authority and attempt.state in ("ready", "unknown"):
        outcome = request.POST.get("outcome")
        if outcome not in ("success", "failed", "cancelled", "pending"):
            raise Http404
        if outcome != "pending":
            MockReceipt.objects.get_or_create(attempt=attempt, defaults={"outcome": outcome})
        verify(attempt)
        return redirect("orders:detail", pk=attempt.order_id)
    return render(request, "payments/mock.html", {"attempt": attempt})


@require_safe
def callback(request):
    if settings.PAYMENT_MODE not in ("mock", "sandbox") or not settings.PAYMENT_ALLOW_MOCK:
        raise Http404
    authority = request.GET.get("Authority")
    if not authority or len(authority) > 100:
        raise Http404
    attempt = get_object_or_404(
        PaymentAttempt,
        authority=authority,
        provider="zarinpal" if settings.PAYMENT_MODE == "sandbox" else "mock",
        environment="sandbox" if settings.PAYMENT_MODE == "sandbox" else "test",
    )
    verify(attempt)
    return render(request, "payments/callback.html")
