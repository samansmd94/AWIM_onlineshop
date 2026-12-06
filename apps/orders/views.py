import uuid

from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from apps.accounts import address_service
from apps.accounts.forms import AddressForm, ProfileForm
from apps.accounts.views import customer_required
from apps.cart.services import ShoppingError
from apps.shipping.services import ShippingError

from .models import Order
from .services import create_order, digest, release, review


@customer_required
@require_http_methods(["GET", "POST"])
def checkout(request, step="profile"):
    user = request.customer_identity
    # A normal revisit after an uncertain response can recover the committed order.
    # The session quote is never exposed in a URL; ownership remains authoritative.
    if step == "review" and request.method == "GET":
        stored = request.session.get("checkout_quote", {})
        if stored.get("customer") == user.pk and stored.get("digest"):
            try:
                token = uuid.UUID(stored.get("token", ""))
            except (ValueError, TypeError, AttributeError):
                token = None
            if token:
                existing = Order.objects.filter(
                    customer=user, token=token, quote_digest=stored["digest"]
                ).first()
                if existing:
                    return redirect("orders:detail", pk=existing.pk)
    # Durable replay precedes any current profile or session progression checks.
    if step == "review" and request.method == "POST":
        try:
            replay_token = uuid.UUID(request.POST.get("token", ""))
        except ValueError:
            replay_token = None
        if replay_token:
            existing = Order.objects.filter(customer=user, token=replay_token).first()
            if existing:
                return redirect("orders:detail", pk=existing.pk)
    profile_complete = bool(
        user.first_name.strip() and user.last_name.strip() and user.mobile_verified_at
    )
    if step == "profile":
        if (
            request.method == "POST"
            and request.POST.get("reuse_profile") == "1"
            and profile_complete
        ):
            return redirect("orders:checkout", step="address")
        form = ProfileForm(request.POST if request.method == "POST" else None, instance=user)
        form.fields["first_name"].required = form.fields["last_name"].required = True
        if request.method == "POST" and form.is_valid() and user.mobile_verified_at:
            profile = form.save(commit=False)
            profile.save(update_fields=form.fields)
            return redirect("orders:checkout", step="address")
        return render(
            request,
            "orders/checkout.html",
            dict(
                step=step,
                form=form,
                reuse_profile=profile_complete
                and request.method == "GET"
                and request.GET.get("edit") != "1",
            ),
        )
    if not user.first_name.strip() or not user.last_name.strip() or not user.mobile_verified_at:
        return redirect("orders:checkout", step="profile")
    if step == "address":
        addresses = user.addresses.select_related("city__province")
        if request.method == "POST":
            try:
                address = get_object_or_404(addresses, pk=int(request.POST.get("address", "")))
            except ValueError:
                messages.error(request, "نشانی معتبر انتخاب کنید.")
                return redirect("orders:checkout", step="address")
            request.session["checkout_address"] = address.pk
            request.session.pop("checkout_quote", None)
            return redirect("orders:checkout", step="shipping")
        selected = request.session.get("checkout_address")
        if selected and not addresses.filter(pk=selected).exists():
            selected = None
        return render(
            request,
            "orders/checkout.html",
            dict(step=step, addresses=addresses, selected_address=selected),
        )
    if step not in ("shipping", "review"):
        return redirect("orders:checkout", step="profile")
    address_id = request.session.get("checkout_address")
    confirmation_error = None
    if step == "review" and request.method == "POST":
        try:
            token = uuid.UUID(request.POST.get("token", ""))
            existing = Order.objects.filter(customer=user, token=token).first()
            if existing:
                return redirect("orders:detail", pk=existing.pk)
            stored = request.session.get("checkout_quote", {})
            if (
                str(token) != stored.get("token")
                or not address_id
                or stored.get("customer") != user.pk
                or stored.get("address") != address_id
                or not stored.get("digest")
            ):
                raise ShoppingError("درخواست معتبر نیست؛ دوباره بررسی کنید.")
            order = create_order(user, address_id, token, stored["digest"])
            return redirect("orders:detail", pk=order.pk)
        except (ShoppingError, ShippingError) as exc:
            confirmation_error = str(exc)
        except ValueError:
            confirmation_error = "درخواست معتبر نیست؛ دوباره بررسی کنید."
    if not address_id:
        return redirect("orders:checkout", step="address")
    try:
        data = review(user, address_id)
    except (ShoppingError, ShippingError) as exc:
        if confirmation_error and confirmation_error != str(exc):
            messages.error(request, confirmation_error)
        return render(request, "orders/checkout.html", dict(step=step, error=str(exc)))
    if confirmation_error:
        messages.error(request, confirmation_error)
    token = None
    if step == "review":
        token = str(uuid.uuid4())
        request.session["checkout_quote"] = dict(
            token=token, digest=digest(data), customer=user.pk, address=address_id
        )
    return render(request, "orders/checkout.html", dict(step=step, quote=data, token=token))


@customer_required
@require_http_methods(["GET", "POST"])
def address(request, pk=None):
    user = request.customer_identity
    item = get_object_or_404(user.addresses, pk=pk) if pk else None
    refresh = request.method == "POST" and "refresh_cities" in request.POST
    initial = (
        {name: request.POST.get(name, "") for name in AddressForm.base_fields if name != "city"}
        if refresh
        else None
    )
    form = AddressForm(
        request.POST if request.method == "POST" and not refresh else None,
        instance=item,
        initial=initial,
    )
    if request.method == "POST" and not refresh and form.is_valid():
        address_service.save_address(user, form)
        return redirect("orders:checkout", step="address")
    return render(request, "orders/checkout.html", dict(step="new_address", form=form))


@customer_required
@require_safe
def history(request):
    return render(
        request,
        "orders/history.html",
        dict(
            page=Paginator(Order.objects.filter(customer=request.customer_identity), 20).get_page(
                request.GET.get("page")
            )
        ),
    )


@customer_required
@require_safe
def detail(request, pk):
    order = get_object_or_404(
        Order.objects.prefetch_related("items"), customer=request.customer_identity, pk=pk
    )
    return render(
        request, "orders/detail.html", dict(order=order, expired=order.expires_at <= timezone.now())
    )


@customer_required
@require_POST
def cancel(request, pk):
    order = get_object_or_404(Order, customer=request.customer_identity, pk=pk)
    try:
        result = release(order.pk, request.customer_identity)
        if result.fulfillment == "cancelled":
            messages.success(request, "سفارش لغو شد.")
    except ShoppingError as exc:
        messages.error(request, str(exc))
    return redirect("orders:detail", pk=pk)
