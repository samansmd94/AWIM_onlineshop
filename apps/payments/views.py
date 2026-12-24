from django.conf import settings
from django.contrib import messages
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from apps.accounts.views import customer_required
from apps.cart.services import ShoppingError
from apps.orders.models import Order

from .gateway import configured_provider, gateway
from .models import MockReceipt, PaymentAttempt
from .services import initiate, matches_provider, verify


@customer_required
@require_POST
def start(request, pk):
    order = get_object_or_404(Order, pk=pk, customer=request.customer_identity)
    try:
        attempt = initiate(order.pk, request.customer_identity)
    except (ShoppingError, ValueError):
        messages.error(request, _("Payment is currently unavailable."))
        return redirect("orders:detail", pk=pk)
    if not attempt.authority:
        return redirect("orders:detail", pk=pk)
    provider = gateway()
    if not matches_provider(attempt, provider):
        return redirect("orders:detail", pk=pk)
    if attempt.provider == "zarinpal":
        if attempt.state == "ready" and attempt.authority and matches_provider(attempt, provider):
            return redirect(provider.redirect_url(attempt.authority))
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
    configured = configured_provider()
    if configured is None:
        raise Http404
    authorities = request.GET.getlist("Authority")
    statuses = request.GET.getlist("Status")
    if len(authorities) != 1 or len(statuses) != 1 or statuses[0] not in {"OK", "NOK"}:
        raise Http404
    authority = authorities[0]
    try:
        provider = gateway()
    except ValueError:
        raise Http404 from None
    if configured[0] == "zarinpal" and not provider.valid_authority(authority):
        raise Http404
    if not authority or len(authority) > 100:
        raise Http404
    attempt = get_object_or_404(
        PaymentAttempt, authority=authority, provider=configured[0], environment=configured[1]
    )
    if not matches_provider(attempt, provider):
        raise Http404
    # NOK is an untrusted browser signal. Keep the durable obligation and
    # allow authoritative reconciliation rather than marking it failed.
    if statuses[0] == "OK":
        try:
            verify(attempt)
        except ShoppingError:
            raise Http404 from None
    return render(request, "payments/callback.html", {"uncertain": statuses[0] == "NOK"})
