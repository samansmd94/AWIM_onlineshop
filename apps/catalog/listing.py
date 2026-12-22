"""Bounded catalog selection, using the same integer pricing rules as effective_price."""

from django.core.paginator import Paginator
from django.db.models import (
    BigIntegerField,
    Case,
    DecimalField,
    Exists,
    F,
    OuterRef,
    Q,
    Subquery,
    Value,
    When,
)
from django.db.models.functions import Cast, Coalesce, Floor, Least

from apps.orders.services import with_reserved

from .models import Discount, Product, Specification, Variant


def matching_variants(*, at, selected_ids, available, discounted, low, high):
    # Numeric intermediates avoid overflow for large integer Toman prices.
    numeric = DecimalField(max_digits=40, decimal_places=0)
    price = Cast(OuterRef("price"), numeric)
    promotions = (
        Discount.objects.filter(
            product_id=OuterRef("product_id"),
            active=True,
        )
        .filter(
            Q(starts_at__isnull=True) | Q(starts_at__lte=at),
            Q(ends_at__isnull=True) | Q(ends_at__gt=at),
            Q(variants__isnull=True) | Q(variants=OuterRef("pk")),
        )
        .annotate(
            candidate=Case(
                When(
                    kind=Discount.Kind.PERCENT,
                    then=Floor((price * (100 - F("value")) + 50) / Value(100)),
                ),
                default=price - F("value"),
                output_field=numeric,
            ),
        )
        .filter(candidate__gt=0)
        .order_by("candidate", "pk")
    )
    variants = with_reserved(Variant.objects.filter(active=True), at=at).annotate(
        listing_price=Least(
            F("price"),
            Coalesce(
                Subquery(promotions.values("candidate")[:1], output_field=numeric),
                F("price"),
                output_field=numeric,
            ),
            output_field=BigIntegerField(),
        )
    )
    for value in selected_ids:
        variants = variants.filter(
            Q(
                Exists(
                    Specification.objects.filter(product_id=OuterRef("product_id"), value_id=value)
                )
            )
            | Q(values=value)
        )
    if available:
        variants = variants.filter(product__selling_enabled=True, stock__gt=F("reserved_count"))
    if discounted:
        variants = variants.filter(listing_price__lt=F("price"))
    if low is not None:
        variants = variants.filter(listing_price__gte=low)
    if high is not None:
        variants = variants.filter(listing_price__lte=high)
    return variants.distinct()


def page_products(products, variants, sort, page_number, *, rating=None, preview=None):
    from apps.reviews.services import with_ratings

    lowest = variants.filter(product_id=OuterRef("pk")).order_by("listing_price", "pk")
    selection = Q(Exists(lowest))
    if preview is not None:
        selection |= (
            Q(demo_key__startswith=Product.PREVIEW_KEY_PREFIX)
            & ~Q(Exists(Variant.objects.filter(product_id=OuterRef("pk"), active=True)))
            & preview
        )
    products = products.filter(selection)
    if rating is not None:
        products = with_ratings(products).filter(rating_average__gte=rating)
    if sort in {"price", "-price"}:
        products = products.alias(listing_min=Subquery(lowest.values("listing_price")[:1]))
        price_order = F("listing_min")
        products = products.order_by(
            price_order.asc(nulls_last=True)
            if sort == "price"
            else price_order.desc(nulls_last=True),
            "-published_at",
            "pk",
        )
    return Paginator(products, 20).get_page(page_number)
