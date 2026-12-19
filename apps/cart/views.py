from urllib.parse import urlencode

from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST, require_safe

from apps.catalog.models import Variant
from apps.catalog.queries import public_products
from apps.catalog.services import available_quantity, display_image, effective_price
from apps.orders.services import with_reserved

from . import services
from .models import CartItem, SavedItem


def lines(data, observations=None):
    visible = set(public_products().filter(variants__pk__in=data).values_list("pk", flat=True))
    variants = {
        v.pk: v
        for v in with_reserved(Variant.objects.filter(pk__in=data))
        .select_related("product")
        .prefetch_related("values__attribute", "product__images", "product__discounts__variants")
    }
    result = []
    for pk, qty in data.items():
        v = variants.get(pk)
        row = {"pk": pk, "quantity": qty, "title": _("Unavailable item"), "valid": False}
        if v and v.product_id in visible:
            price = effective_price(v, discounts=v.product.discounts.all())
            maximum = (
                min(services.limit(), available_quantity(v))
                if v.active and v.product.selling_enabled
                else 0
            )
            row.update(
                product=v.product,
                detail_url=reverse("catalog:detail", args=[v.product.slug])
                + (f"?variant={v.pk}" if v.active else ""),
                title=v.product.display_title,
                image=display_image(v.product, v),
                label="، ".join(value.display_label for value in v.values.all()),
                original=price.original,
                effective=price.effective,
                subtotal=qty * price.effective,
                gross=qty * price.original,
                maximum=maximum,
                valid=qty <= maximum,
                changed=bool(observations and observations.get(pk) not in (None, price.effective)),
            )
        result.append(row)
    return result


@never_cache
@require_safe
def summary(request):
    if request.headers.get("HX-Request") != "true":
        return redirect("cart:page")
    return render_summary(request)


def render_summary(request, error=""):
    quantities = services.quantities(request)
    rows = lines(quantities)
    return render(
        request,
        "shopping/cart_summary.html",
        {
            "rows": rows[:5],
            "units": sum(quantities.values()),
            "error": error,
            "remaining": max(0, len(rows) - 5),
            "total": sum(row["subtotal"] for row in rows if row["valid"]),
            "can_checkout": bool(rows) and all(row["valid"] for row in rows),
        },
        status=422 if error else 200,
    )


@never_cache
@require_safe
def page(request):
    data = services.quantities(request)
    saved = {}
    observations = {}
    if request.user.is_authenticated:
        saved = dict(
            SavedItem.objects.filter(customer_id=request.user.pk).values_list(
                "variant_id", "quantity"
            )
        )
        observations = dict(
            CartItem.objects.filter(cart__customer_id=request.user.pk).values_list(
                "variant_id", "observed_price"
            )
        )
    rows = lines(data, observations)
    valid = [r for r in rows if r["valid"]]
    gross = sum(r["gross"] for r in valid)
    total = sum(r["subtotal"] for r in valid)
    return render(
        request,
        "shopping/cart.html",
        {
            "rows": rows,
            "saved": lines(saved),
            "units": sum(data.values()),
            "gross": gross,
            "discount": gross - total,
            "total": total,
            "invalid": len(valid) != len(rows),
            "merge_pending": request.user.is_authenticated
            and request.session.get(services.MERGE_OWNER) == request.user.pk,
        },
    )


@never_cache
@require_POST
def action(request, action):
    if action == "retry-merge":
        if request.user.is_authenticated:
            services.recover_merge(request)
        return redirect("cart:page")
    if action not in {"add", "update", "remove", "clear", "save", "restore", "discard"}:
        return redirect("cart:page")
    mini_cart = request.headers.get("X-AWIM-Mini-Cart") == "1" and action in {"update", "remove"}
    try:
        pk = services.number(request.POST.get("variant")) if action != "clear" else None
        if action in {"save", "restore", "discard"}:
            if not request.user.is_authenticated:
                if action == "save" and pk in services.guest(request.session):
                    request.session["shopping_pending"] = {"action": "save", "pk": pk}
                target = (
                    reverse("accounts:sign_in") + "?" + urlencode({"next": reverse("cart:page")})
                )
                if request.headers.get("HX-Request") == "true":
                    return HttpResponse(headers={"HX-Redirect": target})
                return redirect(target)
            services.saved_mutation(request, action, pk)
        else:
            qty = (
                services.number(request.POST.get("quantity"))
                if action in {"add", "update"}
                else None
            )
            product = services.number(request.POST.get("product")) if action == "add" else None
            services.mutate(request, action, pk, qty, product)
        if mini_cart:
            return render_summary(request)
        if request.POST.get("automatic") != "1" or action != "update":
            messages.success(request, _("Your cart was updated."))
    except services.ShoppingError as exc:
        if mini_cart:
            return render_summary(request, str(exc))
        messages.error(request, str(exc))
    return redirect("cart:page")


@never_cache
@require_safe
def confirm(request):
    return render(request, "shopping/clear.html")
