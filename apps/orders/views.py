import uuid

from django.conf import settings
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Exists, OuterRef, Prefetch, Subquery, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from apps.accounts import address_service
from apps.accounts.forms import AddressForm, ProfileForm
from apps.accounts.mobile import ascii_digits
from apps.accounts.views import customer_required
from apps.cart.services import ShoppingError
from apps.catalog.models import Product, ProductImage
from apps.payments.gateway import configured_provider
from apps.payments.models import PaymentAttempt
from apps.shipping.services import ShippingError

from .models import Order, OrderItem
from .services import create_order, digest, release, review


def presentation_lines(lines, *, live=False):
    """Attach current illustrative images without changing historical quotes/digests."""
    products = Product.objects.filter(
        pk__in=[row.get("product") for row in lines]
    ).prefetch_related(
        Prefetch(
            "images", queryset=ProductImage.objects.filter(cover=True), to_attr="checkout_covers"
        )
    )
    covers = {product.pk: product for product in products}
    result = []
    for row in lines:
        product = covers.get(row.get("product"))
        result.append(
            {
                **row,
                "title": product.display_title if live and product else row["title"],
                "catalog_product": product,
                "image": product.checkout_covers[0]
                if product and product.checkout_covers
                else None,
            }
        )
    return result


def checkout_navigation(request):
    user = request.customer_identity
    profile_ready = bool(
        user.first_name.strip() and user.last_name.strip() and user.mobile_verified_at
    )
    review_ready = False
    if profile_ready and request.session.get("checkout_address"):
        try:
            review(user, request.session["checkout_address"])
            review_ready = True
        except (ShoppingError, ShippingError):
            pass
    return {"profile_ready": profile_ready, "review_ready": review_ready}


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
            request.session.pop("checkout_quote", None)
            return redirect("orders:checkout", step="address")
        return render(
            request,
            "orders/checkout.html",
            dict(
                step=step,
                **checkout_navigation(request),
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
                messages.error(request, _("Select a valid address."))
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
            dict(
                step=step,
                addresses=addresses,
                selected_address=selected,
                **checkout_navigation(request),
            ),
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
                raise ShoppingError(_("The request is invalid. Check it again."))
            order = create_order(user, address_id, token, stored["digest"])
            return redirect("orders:detail", pk=order.pk)
        except (ShoppingError, ShippingError) as exc:
            confirmation_error = str(exc)
        except ValueError:
            confirmation_error = _("The request is invalid. Check it again.")
    if not address_id:
        return redirect("orders:checkout", step="address")
    try:
        data = review(user, address_id)
    except (ShoppingError, ShippingError) as exc:
        if confirmation_error and confirmation_error != str(exc):
            messages.error(request, confirmation_error)
        return render(
            request, "orders/checkout.html", dict(step=step, error=str(exc), profile_ready=True)
        )
    if confirmation_error:
        messages.error(request, confirmation_error)
    token = None
    if step == "review":
        token = str(uuid.uuid4())
        request.session["checkout_quote"] = dict(
            token=token, digest=digest(data), customer=user.pk, address=address_id
        )
    return render(
        request,
        "orders/checkout.html",
        dict(
            step=step,
            quote=data,
            token=token,
            display_lines=presentation_lines(data["lines"], live=True),
            profile_ready=True,
            review_ready=True,
        ),
    )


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
        request.session.pop("checkout_quote", None)
        return redirect("orders:checkout", step="address")
    return render(
        request,
        "orders/checkout.html",
        dict(step="new_address", form=form, **checkout_navigation(request)),
    )


@customer_required
@require_safe
def history(request):
    orders = Order.objects.filter(customer=request.customer_identity)
    query = ascii_digits(request.GET.get("q", "").strip()).upper()
    payment = request.GET.get("payment", "")
    fulfillment = request.GET.get("fulfillment", "")
    if query:
        number = query.removeprefix("GJ-ORD-").removeprefix("AWIM-ORD-")
        orders = (
            orders.filter(pk=int(number))
            if number.isascii() and number.isdecimal() and len(number) <= 18
            else orders.none()
        )
    if payment in Order.Payment.values:
        orders = orders.filter(payment=payment)
    if fulfillment in Order.Fulfillment.values:
        orders = orders.filter(fulfillment=fulfillment)
    latest = PaymentAttempt.objects.filter(order_id=OuterRef("pk")).order_by("-pk")
    orders = orders.annotate(
        units=Sum("items__quantity"),
        attempt_state=Subquery(latest.values("state")[:1]),
        blocked=Exists(
            PaymentAttempt.objects.filter(
                order_id=OuterRef("pk"),
                state__in=["requesting", "ready", "unknown", "verified", "reconcile"],
            )
        ),
        invalid_reservation=Exists(
            OrderItem.objects.filter(order_id=OuterRef("pk")).exclude(
                reservation__state="active", reservation__expires_at__gt=timezone.now()
            )
        ),
    ).order_by("-created_at", "-pk")
    page = Paginator(orders, 20).get_page(request.GET.get("page"))
    now = timezone.now()
    for order in page:
        order.can_continue = (
            configured_provider() is not None
            and order.payment == "pending"
            and order.fulfillment == "pending"
            and order.expires_at > now
            and order.total > 0
            and bool(order.units)
            and not order.blocked
            and not order.invalid_reservation
        )
    filters = request.GET.copy()
    filters.pop("page", None)
    return render(
        request,
        "orders/history.html",
        {
            "page": page,
            "q": request.GET.get("q", ""),
            "payment": payment,
            "fulfillment": fulfillment,
            "payment_choices": Order.Payment.choices,
            "fulfillment_choices": Order.Fulfillment.choices,
            "filters": filters.urlencode(),
            "filtered": bool(query or payment or fulfillment),
        },
    )


@customer_required
@require_safe
def detail(request, pk):
    order = get_object_or_404(
        Order.objects.prefetch_related("items"), customer=request.customer_identity, pk=pk
    )
    from apps.reviews.services import eligible_items

    review_products = Product.objects.filter(
        pk__in=eligible_items(request.customer_identity)
        .filter(order=order)
        .values("variant__product_id"),
        status="published",
    )
    attempt = order.payments.order_by("-pk").first()
    return render(
        request,
        "orders/detail.html",
        dict(
            order=order,
            review_products=review_products,
            display_lines=presentation_lines([item.snapshot for item in order.items.all()]),
            expired=order.expires_at <= timezone.now(),
            payment_mode=settings.PAYMENT_MODE if configured_provider() else "disabled",
            payment_attempt=attempt,
            initiation_pending=attempt
            and not attempt.authority
            and attempt.state in ("unknown", "requesting"),
        ),
    )


@customer_required
@require_POST
def cancel(request, pk):
    order = get_object_or_404(Order, customer=request.customer_identity, pk=pk)
    try:
        result = release(order.pk, request.customer_identity)
        if result.fulfillment == "cancelled":
            messages.success(request, _("The order was cancelled."))
    except ShoppingError as exc:
        messages.error(request, str(exc))
    return redirect("orders:detail", pk=pk)
