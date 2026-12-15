from django.conf import settings
from django.db.models import (
    DecimalField,
    Exists,
    ExpressionWrapper,
    F,
    OuterRef,
    Q,
)
from django.db.models.expressions import RawSQL
from django.db.models.functions import Cast
from django.utils import timezone

from .models import Discount, Product, ProductImage, Variant, normalized


def public_products(
    *,
    category=None,
    descendants=False,
    featured=False,
    in_stock=None,
    available=None,
    search="",
    offers=False,
    at=None,
):
    inactive = RawSQL(
        """WITH RECURSIVE hidden(id) AS (
            SELECT id FROM catalog_category WHERE NOT active
            UNION SELECT child.id FROM catalog_category child
            JOIN hidden ON child.parent_id = hidden.id
        ) SELECT id FROM hidden""",
        [],
    )
    products = Product.objects.filter(status=Product.Status.PUBLISHED).exclude(
        primary_category_id__in=inactive
    )
    products = products.filter(
        Exists(ProductImage.objects.filter(product_id=OuterRef("pk"), cover=True).exclude(file="")),
        Q(Exists(Variant.objects.filter(product_id=OuterRef("pk"), active=True)))
        | Q(demo_key__startswith=Product.PREVIEW_KEY_PREFIX),
    )
    if not getattr(settings, "AWIM_DEMO_IMPORT_ENABLED", False):
        products = products.exclude(demo_key__startswith=Product.PREVIEW_KEY_PREFIX)
    if category is not None:
        if not category.hierarchy_active():
            return products.none()
        category_ids = [category.pk]
        if descendants:
            category_ids = RawSQL(
                """WITH RECURSIVE branch(id) AS (
                    SELECT id FROM catalog_category WHERE id=%s
                    UNION SELECT child.id FROM catalog_category child
                      JOIN branch ON child.parent_id=branch.id WHERE child.active
                ) SELECT id FROM branch""",
                [category.pk],
            )
        products = products.filter(primary_category_id__in=category_ids).distinct()
    if featured:
        products = products.filter(featured=True)
    from apps.orders.services import with_reserved

    available_variants = with_reserved(
        Variant.objects.filter(product_id=OuterRef("pk"), active=True), at=at
    ).filter(stock__gt=F("reserved_count"))
    if in_stock is not None:
        stock = available_variants
        products = products.filter(Exists(stock) if in_stock else ~Exists(stock))
    if available is not None:
        sellable = available_variants
        condition = Q(selling_enabled=True) & Q(Exists(sellable))
        products = products.filter(condition if available else ~condition)
    if offers:
        at = at or timezone.now()
        eligible = Variant.objects.filter(product_id=OuterRef("product_id"), active=True)
        promotion = Discount.objects.filter(product_id=OuterRef("pk"), active=True).filter(
            Q(starts_at__isnull=True) | Q(starts_at__lte=at),
            Q(ends_at__isnull=True) | Q(ends_at__gt=at),
        )
        targets = Discount.variants.through.objects.filter(discount_id=OuterRef(OuterRef("pk")))
        included = targets.filter(variant_id=OuterRef("pk"))
        matching = eligible.filter(~Exists(targets) | Exists(included)).filter(
            price__gt=OuterRef("value")
        )
        percent = (
            eligible.filter(
                ~Exists(targets) | Exists(included),
                price__gt=0,
            )
            .alias(
                savings=ExpressionWrapper(
                    Cast(F("price"), DecimalField(max_digits=30, decimal_places=0))
                    * OuterRef("value"),
                    output_field=DecimalField(max_digits=30, decimal_places=0),
                )
            )
            .filter(savings__gt=50)
        )
        promotion = promotion.filter(
            Q(kind=Discount.Kind.FIXED) & Exists(matching)
            | Q(kind=Discount.Kind.PERCENT) & Exists(percent)
        )
        products = products.filter(Exists(promotion))
    if search:
        from django.db.models import Func, Value

        from .models import TEXT_MAP

        source = "".join(map(chr, TEXT_MAP))
        target = source.translate(TEXT_MAP)
        products = products.alias(
            search_title=Func(F("title"), Value(source), Value(target), function="translate")
        ).filter(search_title__icontains=normalized(search))
    return products.select_related("primary_category").order_by("-published_at", "pk")


def public_variant(sku):
    return (
        Variant.objects.filter(
            sku=normalized(sku).upper(), active=True, product__in=public_products()
        )
        .select_related("product__primary_category")
        .first()
    )
