import uuid

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import DatabaseError, transaction
from django.utils.translation import gettext

from apps.catalog.models import Product, Variant
from apps.catalog.queries import public_products
from apps.catalog.services import effective_price

from .models import Cart, CartItem, MergeReceipt, SavedItem

KEY = "shopping_cart_v1"
MERGE_OWNER = "shopping_merge_owner"


class ShoppingError(ValueError):
    pass


def limit():
    return getattr(settings, "CART_MAX_QUANTITY", 99)


def line_limit():
    return getattr(settings, "CART_MAX_LINES", 100)


def number(value):
    value = str(value).translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789"))
    if not value.isascii() or not value.isdecimal() or len(value) > 18 or int(value) < 1:
        raise ShoppingError(gettext("The entered value is invalid."))
    return int(value)


def guest(session):
    raw = session.get(KEY, {})
    if not isinstance(raw, dict) or raw.get("version") != 1:
        return {}
    lines = raw.get("lines", {})
    if not isinstance(lines, dict):
        return {}
    result = {}
    for key, val in list(lines.items())[: line_limit()]:
        try:
            pk, qty = number(key), number(val)
            if qty <= limit():
                result[pk] = qty
        except ShoppingError:
            continue
    return result


def save_guest(session, lines):
    session[KEY] = {
        "version": 1,
        "token": str(uuid.uuid4()),
        "lines": {str(k): v for k, v in lines.items()},
    }


def lock_customer(user):
    get_user_model().objects.select_for_update().get(pk=user.pk)


def eligible(pk, quantity, product_id=None):
    v = (
        Variant.objects.filter(
            pk=pk, active=True, product__in=public_products(), product__selling_enabled=True
        )
        .exclude(product__demo_key__startswith=Product.PREVIEW_KEY_PREFIX)
        .select_related("product")
        .first()
    )
    if not v or (product_id is not None and v.product_id != product_id):
        raise ShoppingError(gettext("This product is currently unavailable for purchase."))
    from apps.orders.services import available

    if quantity < 1 or quantity > min(limit(), available(v)):
        raise ShoppingError(gettext("The requested quantity exceeds stock or the allowed limit."))
    return v


def quantities(request):
    if request.user.is_authenticated:
        return dict(
            CartItem.objects.filter(cart__customer=request.user.pk).values_list(
                "variant_id", "quantity"
            )
        )
    return guest(request.session)


@transaction.atomic
def mutate(request, action, pk=None, qty=None, product_id=None):
    user = request.user
    if user.is_authenticated:
        lock_customer(user)
    lines = quantities(request)
    if action == "clear":
        lines = {}
    elif action == "remove":
        lines.pop(pk, None)
    else:
        if action == "update" and pk not in lines:
            raise ShoppingError(gettext("The item is not in your cart."))
        target = qty + lines.get(pk, 0) if action == "add" else qty
        v = eligible(pk, target, product_id)
        if pk not in lines and len(lines) >= line_limit():
            raise ShoppingError(gettext("The cart is full."))
        lines[pk] = target
    if not user.is_authenticated:
        save_guest(request.session, lines)
        return
    cart = Cart.objects.filter(customer_id=user.pk).first()
    if action in ("clear", "remove"):
        if cart:
            qs = cart.items.all()
            if action == "remove":
                qs = qs.filter(variant_id=pk)
            qs.delete()
    else:
        cart = cart or Cart.objects.create(customer_id=user.pk)
        CartItem.objects.update_or_create(
            cart=cart,
            variant_id=pk,
            defaults={"quantity": lines[pk], "observed_price": effective_price(v).effective},
        )


@transaction.atomic
def merge(user, session):
    lines = guest(session)
    if not lines:
        return []
    try:
        token = uuid.UUID(session[KEY]["token"])
    except (KeyError, ValueError, TypeError):
        raise ShoppingError(gettext("The guest cart is invalid.")) from None
    lock_customer(user)
    receipt, created = MergeReceipt.objects.get_or_create(
        token=token, defaults={"customer_id": user.pk}
    )
    if receipt.customer_id != user.pk:
        raise ShoppingError(gettext("The guest cart has already been used."))
    if not created:
        return []
    cart, _ = Cart.objects.get_or_create(customer_id=user.pk)
    existing = dict(cart.items.values_list("variant_id", "quantity"))
    warnings = []
    for pk, qty in lines.items():
        v = Variant.objects.filter(pk=pk).first()
        if not v or (pk not in existing and len(existing) >= line_limit()):
            warnings.append(
                gettext("An item was not merged because it was removed or the cart was full.")
            )
            continue
        requested = existing.get(pk, 0) + qty
        target = min(limit(), requested)
        if target != requested:
            warnings.append(gettext("Item quantity was limited to the maximum during merge."))
        try:
            eligible(pk, target)
        except ShoppingError:
            try:
                current = eligible(pk, 1)
                from apps.orders.services import available

                target = min(target, available(current))
                warnings.append(gettext("Item quantity was adjusted during merge."))
            except ShoppingError:
                warnings.append(gettext("An item remains in the cart but cannot be purchased."))
        CartItem.objects.update_or_create(
            cart=cart,
            variant_id=pk,
            defaults={"quantity": target, "observed_price": effective_price(v).effective},
        )
        existing[pk] = target
    return warnings


@transaction.atomic
def saved_mutation(request, action, pk):
    lock_customer(request.user)
    customer_id = request.user.pk
    saved = SavedItem.objects.filter(customer_id=customer_id, variant_id=pk).first()
    if action == "save":
        qty = quantities(request).get(pk)
        if not qty or not Variant.objects.filter(pk=pk).exists():
            raise ShoppingError(gettext("The item is not present in the cart."))
        total = qty + (saved.quantity if saved else 0)
        if total > limit():
            raise ShoppingError(gettext("The quantity exceeds the allowed limit."))
        SavedItem.objects.update_or_create(
            customer_id=customer_id, variant_id=pk, defaults={"quantity": total}
        )
        mutate(request, "remove", pk)
    elif saved:
        if action == "restore":
            mutate(request, "add", pk, saved.quantity)
        saved.delete()
    else:
        raise ShoppingError(gettext("The item is not in saved items."))


def recover_merge(request):
    """Retry only for the verified customer bound to this session."""
    from django.contrib import messages

    from apps.wishlist.views import change

    if request.session.get(MERGE_OWNER) != request.user.pk:
        return False
    try:
        for warning in merge(request.user, request.session):
            messages.warning(request, warning)
    except (DatabaseError, ShoppingError):
        messages.warning(request, gettext("Cart merge failed. Please try again."))
        return False
    request.session.pop(KEY, None)
    request.session.pop(MERGE_OWNER, None)
    intent = request.session.pop("shopping_pending", {})
    try:
        if intent.get("action") == "favorite":
            change(request.user, number(intent.get("pk")))
        elif intent.get("action") == "save":
            saved_mutation(request, "save", number(intent.get("pk")))
    except (ShoppingError, DatabaseError):
        messages.warning(request, gettext("The saved-item operation failed. Please try again."))
    return True
