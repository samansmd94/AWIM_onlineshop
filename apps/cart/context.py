from django import template
from django.db.models import Sum

from apps.wishlist.models import WishlistItem

from .models import CartItem
from .services import guest

register = template.Library()


def shopping(request):
    if not request or getattr(request, "admin_context", False):
        return {}
    if request.user.is_authenticated:
        ids = set(
            WishlistItem.objects.filter(customer_id=request.user.pk).values_list(
                "product_id", flat=True
            )
        )
        count = (
            CartItem.objects.filter(cart__customer_id=request.user.pk).aggregate(n=Sum("quantity"))[
                "n"
            ]
            or 0
        )
    else:
        ids = set()
        count = sum(guest(request.session).values())
    return {"favorite_ids": ids, "favorite_count": len(ids), "cart_count": count}
