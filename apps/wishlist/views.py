from urllib.parse import urlencode

from django.contrib import messages
from django.db import transaction
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST, require_safe

from apps.accounts.views import customer_required, safe_next
from apps.cart.services import ShoppingError, lock_customer, number
from apps.catalog.queries import public_products
from apps.catalog.views import card, prepared

from .models import WishlistItem


@transaction.atomic
def change(user, pk, remove=False):
    lock_customer(user)
    if remove:
        WishlistItem.objects.filter(customer_id=user.pk, product_id=pk).delete()
    elif public_products().filter(pk=pk).exists():
        WishlistItem.objects.get_or_create(customer_id=user.pk, product_id=pk)
    else:
        raise ShoppingError(_("The product is unavailable."))


@never_cache
@customer_required
@require_safe
def page(request):
    ids = list(
        WishlistItem.objects.filter(customer_id=request.user.pk).values_list(
            "product_id", flat=True
        )
    )
    products = list(prepared(public_products().filter(pk__in=ids)))
    return render(
        request,
        "shopping/wishlist.html",
        {
            "items": [card(p, timezone.now()) for p in products],
            "unavailable": set(ids) - {p.pk for p in products},
        },
    )


@never_cache
@require_POST
def action(request):
    target = safe_next(request.POST.get("next"))
    try:
        pk = number(request.POST.get("product"))
        operation = request.POST.get("action")
        if operation not in {"add", "remove"}:
            raise ShoppingError(_("The operation is invalid."))
        remove = operation == "remove"
        if not request.user.is_authenticated:
            if not remove and public_products().filter(pk=pk).exists():
                request.session["shopping_pending"] = {"action": "favorite", "pk": pk}
            return redirect(reverse("accounts:sign_in") + "?" + urlencode({"next": target}))
        change(request.user, pk, remove)
        messages.success(request, _("Favorites updated."))
    except ShoppingError as exc:
        messages.error(request, str(exc))
    return redirect(target)
