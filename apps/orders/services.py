import hashlib
import json
import uuid
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import connection, transaction
from django.db.models import IntegerField, OuterRef, Q, Subquery, Sum
from django.db.models.functions import Coalesce
from django.utils import timezone
from django.utils.translation import gettext as _

from apps.accounts.models import Address
from apps.cart.models import CartItem
from apps.cart.services import ShoppingError, eligible
from apps.catalog.models import Product, Variant
from apps.catalog.services import effective_price
from apps.notifications.orders import notify
from apps.payments.evidence import verified_attempts
from apps.shipping.services import lock_configuration
from apps.shipping.services import quote as shipping_quote

from .models import InventoryReservation, Order, OrderItem, OrderStatusHistory


def held(at):
    from apps.payments.models import PaymentAttempt

    pending = PaymentAttempt.objects.filter(
        state__in=("requesting", "unknown"), authority__isnull=True
    ).values("order_id")
    return Q(expires_at__gt=at) | Q(item__order_id__in=pending)


def with_reserved(query, *, at=None):
    rows = (
        InventoryReservation.objects.filter(
            held(at or timezone.now()), variant_id=OuterRef("pk"), state="active"
        )
        .order_by()
        .values("variant_id")
        .annotate(total=Sum("quantity"))
        .values("total")
    )
    return query.annotate(reserved_count=Coalesce(Subquery(rows, output_field=IntegerField()), 0))


def reserved(variant_id):
    return (
        InventoryReservation.objects.filter(
            held(timezone.now()), variant_id=variant_id, state="active"
        ).aggregate(total=Sum("quantity"))["total"]
        or 0
    )


def available(variant):
    count = getattr(variant, "reserved_count", None)
    return max(0, variant.stock - (reserved(variant.pk) if count is None else count))


def review(user, address_id):
    if not user.first_name.strip() or not user.last_name.strip() or not user.mobile_verified_at:
        raise ShoppingError(_("Complete your personal information."))
    address = (
        Address.objects.select_related("city__province").filter(owner=user, pk=address_id).first()
    )
    if not address:
        raise ShoppingError(_("Select a valid address."))
    lines = []
    for line in CartItem.objects.filter(cart__customer=user).order_by("variant_id"):
        v = eligible(line.variant_id, line.quantity)
        p = effective_price(v)
        lines.append(
            dict(
                variant=v.pk,
                product=v.product_id,
                title=v.product.title,
                sku=v.sku,
                product_sku=v.product.catalog_sku,
                values=list(v.values.order_by("pk").values_list("attribute__name", "name")),
                quantity=line.quantity,
                original=p.original,
                effective=p.effective,
                discount_id=p.discount_id,
            )
        )
    if not lines:
        raise ShoppingError(_("Cart is empty."))
    subtotal = sum(row["original"] * row["quantity"] for row in lines)
    net = sum(row["effective"] * row["quantity"] for row in lines)
    shipping = shipping_quote(address.city_id, net)
    return dict(
        customer=dict(
            id=user.pk,
            first_name=user.first_name,
            last_name=user.last_name,
            mobile=user.mobile,
            email=user.email,
        ),
        address=dict(
            id=address.pk,
            recipient=address.recipient,
            mobile=address.mobile,
            postal_code=address.postal_code,
            street=address.street,
            city_id=address.city_id,
            province_id=address.city.province_id,
            city=address.city.name,
            province=address.city.province.name,
        ),
        lines=lines,
        subtotal=subtotal,
        discount=subtotal - net,
        shipping=shipping,
        total=net + shipping["fee"],
    )


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


@transaction.atomic
def create_order(user, address_id, token, expected):
    if not isinstance(token, uuid.UUID):
        raise ShoppingError(_("The order request is invalid."))
    user = get_user_model().objects.select_for_update().get(pk=user.pk)
    existing = Order.objects.filter(token=token).first()
    if existing:
        if existing.customer_id != user.pk or existing.quote_digest != expected:
            raise ShoppingError(_("The order request is invalid."))
        return existing
    # Serialize reuse of the same UUID even across different customer locks.
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT pg_advisory_xact_lock(%s)",
            [int.from_bytes(token.bytes[:8], "big", signed=True)],
        )
    existing = Order.objects.filter(token=token).first()
    if existing:
        if existing.customer_id != user.pk or existing.quote_digest != expected:
            raise ShoppingError(_("The order request is invalid."))
        return existing
    from apps.store.services import ensure_open

    ensure_open()
    lock_configuration()
    ids = list(CartItem.objects.filter(cart__customer=user).values_list("variant_id", flat=True))
    list(
        Product.objects.select_for_update()
        .filter(pk__in=Variant.objects.filter(pk__in=ids).values("product_id"))
        .order_by("pk")
    )
    list(Variant.objects.select_for_update().filter(pk__in=ids).order_by("pk"))
    data = review(user, address_id)
    if digest(data) != expected:
        raise ShoppingError(_("The order information has changed. Check it again."))
    expiry = timezone.now() + timedelta(minutes=settings.ORDER_RESERVATION_MINUTES)
    order = Order.objects.create(
        customer=user,
        token=token,
        quote_digest=expected,
        customer_snapshot=data["customer"],
        address_snapshot=data["address"],
        shipping_snapshot=data["shipping"],
        subtotal=data["subtotal"],
        discount=data["discount"],
        shipping_fee=data["shipping"]["fee"],
        total=data["total"],
        expires_at=expiry,
    )
    for row in data["lines"]:
        item = OrderItem.objects.create(
            order=order,
            variant_id=row["variant"],
            snapshot=row,
            quantity=row["quantity"],
            original=row["original"],
            effective=row["effective"],
            subtotal=row["quantity"] * row["effective"],
        )
        InventoryReservation.objects.create(
            item=item, variant_id=row["variant"], quantity=row["quantity"], expires_at=expiry
        )
    CartItem.objects.filter(cart__customer=user, variant_id__in=ids).delete()
    event = OrderStatusHistory.objects.create(
        order=order, actor=user, previous="", current="pending", reason="ثبت سفارش"
    )
    notify(event)
    return order


@transaction.atomic
def release(order_id, actor=None, *, expired=False):
    order = Order.objects.select_for_update().get(pk=order_id)
    if actor is None and not expired:
        raise ShoppingError(_("Access denied (orders)"))
    if (
        actor
        and actor.pk != order.customer_id
        and not (actor.is_staff and actor.has_perm("orders.change_order"))
    ):
        raise ShoppingError(_("Access denied (orders)"))
    if order.fulfillment in ("cancelled", "expired"):
        return order
    if (
        order.payment != "pending"
        or order.fulfillment != "pending"
        or (expired and order.expires_at > timezone.now())
    ):
        raise ShoppingError(_("The order cannot be cancelled."))
    if order.payments.filter(state__in=("requesting", "unknown"), authority__isnull=True).exists():
        if expired:
            return order
        raise ShoppingError(_("The order cannot be cancelled."))
    order.fulfillment = "expired" if expired else "cancelled"
    order.save(update_fields=["fulfillment"])
    InventoryReservation.objects.filter(item__order=order, state="active").update(
        state="expired" if expired else "released"
    )
    event = OrderStatusHistory.objects.create(
        order=order,
        actor=actor,
        previous="pending",
        current=order.fulfillment,
        reason="انقضای رزرو" if expired else "لغو سفارش",
    )
    notify(event)
    return order


@transaction.atomic
def advance_fulfillment(order_id, actor, target):
    if not actor.is_staff or not actor.has_perm("orders.change_order"):
        raise ShoppingError(_("Access denied (orders)"))
    order = Order.objects.select_for_update().get(pk=order_id)
    matrix = {
        "pending": "confirmed",
        "confirmed": "processing",
        "processing": "shipped",
        "shipped": "delivered",
    }
    if order.payment != "paid" or matrix.get(order.fulfillment) != target:
        raise ShoppingError(_("Changing the order status is not permitted."))
    # Legacy paid records are not evidence of a verified, consumed payment.
    if (
        not verified_attempts(order_id=order.pk, amount=order.total).exists()
        or not order.items.exists()
        or order.items.exclude(reservation__state="consumed").exists()
    ):
        raise ShoppingError(_("The order payment and inventory have not been confirmed."))
    if target == "shipped" and not order.tracking.strip():
        raise ShoppingError(_("Record the shipping tracking code."))
    previous = order.fulfillment
    order.fulfillment = target
    order.save(update_fields=["fulfillment"])
    event = OrderStatusHistory.objects.create(
        order=order, actor=actor, previous=previous, current=target, reason="تغییر وضعیت توسط مدیر"
    )
    notify(event)
    return order
