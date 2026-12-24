import hashlib
from dataclasses import dataclass

from django.core.exceptions import ValidationError
from django.db import IntegrityError, OperationalError, connection, transaction
from django.utils import timezone
from django.utils.translation import gettext

from .ledger import record
from .models import Discount, Product, RetiredSKU, Variant, VariantValue, normalized


def sku_code(raw="", *, allow_product=None):
    """Allocate within the shared namespace under a transaction-scoped lock."""
    manual = normalized(raw).upper()
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(%s)", [503103])
        while True:
            if manual:
                code = manual
            else:
                cursor.execute("SELECT nextval('catalog_sku_number')")
                code = f"AWIM-{cursor.fetchone()[0]:06d}"
            Variant._meta.get_field("sku").clean(code, None)
            used_by_parent = Product.objects.filter(reserved_sku=code).exclude(pk=allow_product)
            if (
                not used_by_parent.exists()
                and not Variant.objects.filter(sku=code).exists()
                and not RetiredSKU.objects.filter(pk=code).exists()
            ):
                return code
            if manual:
                raise ValidationError(gettext("The item identifier is duplicated."))


@transaction.atomic
def assign_parent_sku(product, manual=""):
    current = Product.objects.select_for_update().get(pk=product.pk)
    product.reserved_sku = current.reserved_sku
    existing = current.catalog_sku
    manual = normalized(manual).upper()
    if existing and (not manual or manual == existing):
        return existing
    code = sku_code(manual)
    if existing:
        RetiredSKU.objects.get_or_create(code=existing)
    if current.kind == Product.Kind.SIMPLE and not current.reserved_sku and existing:
        variant = current.variants.select_for_update().get()
        variant.sku = code
        variant.save(update_fields=["sku", "updated_at"])
    else:
        product.reserved_sku = code
        Product.objects.filter(pk=product.pk).update(reserved_sku=code)
    return code


@transaction.atomic
def save_variant(
    variant, values, *, actor=None, reason="service", source="service", operation=None
):
    product = Product.objects.select_for_update().get(pk=variant.product_id)
    if product.status == Product.Status.ARCHIVED:
        raise ValidationError(gettext("An archived product cannot be edited."))
    if product.development_preview and (variant.stock or product.selling_enabled):
        raise ValidationError(
            gettext("Development previews must have selling disabled and no stock.")
        )
    values = list(values)
    attribute_ids = [value.attribute_id for value in values]
    configured = set(product.variation_attributes.values_list("pk", flat=True))
    expected = configured if product.kind == Product.Kind.VARIABLE else set()
    if len(set(attribute_ids)) != len(attribute_ids) or set(attribute_ids) != expected:
        raise ValidationError(
            gettext("Select exactly one value for each product variant attribute.")
        )
    if product.kind == Product.Kind.VARIABLE and not values:
        raise ValidationError(gettext("Define the product variant attributes first."))
    variant.signature = hashlib.sha256(
        ",".join(str(pk) for pk in sorted(value.pk for value in values)).encode()
    ).hexdigest()
    editing = bool(variant.pk)
    if editing:
        existing = Variant.objects.select_for_update().get(pk=variant.pk)
        if existing.product_id != product.pk or existing.signature != variant.signature:
            raise ValidationError(
                gettext("The existing item's product and combination cannot be changed.")
            )
        variant.sku = existing.sku
        variant.stock = existing.stock
        if product.status == Product.Status.PUBLISHED and existing.active and not variant.active:
            if not product.variants.filter(active=True).exclude(pk=variant.pk).exists():
                raise ValidationError(gettext("A published product must have an active item."))
    elif product.status != Product.Status.DRAFT:
        raise ValidationError(gettext("Items can only be added in draft status."))
    if not editing:
        shared = product.reserved_sku if product.kind == Product.Kind.SIMPLE else None
        variant.sku = sku_code(shared or variant.sku, allow_product=product.pk if shared else None)
    variant.full_clean(exclude={"sku"})
    try:
        with transaction.atomic():
            variant.save()
    except IntegrityError as error:
        raise ValidationError(
            gettext("The item identifier or combination is duplicated.")
        ) from error
    if not editing:
        VariantValue.objects.bulk_create(
            VariantValue(variant=variant, value=value) for value in values
        )
        if shared:
            Product.objects.filter(pk=product.pk).update(reserved_sku=None)
    if editing:
        record(
            variant,
            "price",
            existing.price,
            variant.price,
            actor=actor,
            reason=reason,
            source=source,
            operation=operation,
        )
    elif variant.stock:
        record(
            variant,
            "initial",
            0,
            variant.stock,
            actor=actor,
            reason=gettext("Initial inventory"),
            source=source,
        )
    return variant


@transaction.atomic
def adjust_stock(
    variant_id,
    *,
    delta=None,
    quantity=None,
    actor=None,
    reason="service",
    source="service",
    operation=None,
    initial=False,
):
    if (delta is None) == (quantity is None):
        raise ValidationError(gettext("Enter either a quantity adjustment or the final stock."))
    value = quantity if delta is None else delta
    if type(value) is not int:
        raise ValidationError(gettext("Stock must be an integer."))
    variant = Variant.objects.select_for_update().get(pk=variant_id)
    stock = quantity if delta is None else variant.stock + delta
    if variant.product.development_preview and stock:
        raise ValidationError(gettext("Development previews must have no stock."))
    if not 0 <= stock <= 2147483647:
        raise ValidationError(gettext("Stock is outside the permitted range."))
    from apps.orders.services import reserved

    if stock < reserved(variant.pk):
        raise ValidationError(gettext("Stock is below the active reservation quantity."))
    if stock == variant.stock:
        return variant
    record(
        variant,
        "initial" if initial else "stock",
        variant.stock,
        stock,
        actor=actor,
        reason=reason,
        source=source,
        operation=operation,
    )
    variant.stock = stock
    variant.save(update_fields=["stock", "updated_at"])
    return variant


def stock_status(variant):
    quantity = available_quantity(variant)
    if quantity == 0:
        return "out"
    return "low" if quantity <= variant.low_stock_threshold else "in"


def validate_publication(product):
    errors = {}
    if not product.title.strip():
        errors["title"] = gettext("A product name is required for publication.")
    if not product.slug:
        errors["slug"] = gettext("A slug is required for publication.")
    if not product.primary_category.hierarchy_active():
        errors["primary_category"] = gettext("The category and its parents must be active.")
    if not product.images.filter(cover=True).exclude(file="").exists():
        errors["images"] = gettext(
            "A primary image is required for publication. Select the image file again."
        )
    if errors:
        raise ValidationError(errors)
    product.full_clean()
    if product.development_preview:
        variants = list(product.variants.all())
        if (
            len(variants) > 1
            or any(v.stock or not v.active for v in variants)
            or not product.catalog_sku
        ):
            raise ValidationError(
                gettext("A preview must have an identifier and must have no stock.")
            )
        return
    variants = list(product.variants.prefetch_related("values__attribute"))
    active = [variant for variant in variants if variant.active]
    if not active or (product.kind == Product.Kind.SIMPLE and len(variants) != 1):
        raise ValidationError(gettext("The sellable item combination is invalid for publication."))
    attributes = set(product.variation_attributes.values_list("pk", flat=True))
    if (product.kind == Product.Kind.VARIABLE) != bool(attributes):
        raise ValidationError(gettext("Variant attributes are incompatible with the product type."))
    for variant in variants:
        assigned = [value.attribute_id for value in variant.values.all()]
        if set(assigned) != attributes or len(assigned) != len(attributes):
            raise ValidationError(
                gettext("The item attribute combination is incompatible with the product.")
            )


@transaction.atomic
def set_status(product_id, status):
    product = Product.objects.select_for_update().get(pk=product_id)
    if status not in Product.Status.values or product.status == Product.Status.ARCHIVED:
        raise ValidationError(gettext("Changing this product's status is not permitted."))
    if status == Product.Status.PUBLISHED:
        validate_publication(product)
        product.published_at = product.published_at or timezone.now()
    product.status = status
    fields = ["status", "published_at", "updated_at"]
    if status == Product.Status.ARCHIVED:
        product.selling_enabled = False
        fields.append("selling_enabled")
    product.save(update_fields=fields)
    return product


@dataclass(frozen=True)
class Price:
    original: int
    effective: int
    discount_id: int | None = None

    @property
    def discount_amount(self):
        return self.original - self.effective

    @property
    def discount_percent(self):
        return self.discount_amount * 100 // self.original


def effective_price(variant, *, at=None, discounts=None):
    at = at or timezone.now()
    if discounts is None:
        discounts = variant.product.discounts.prefetch_related("variants").order_by("pk")
    best = Price(variant.price, variant.price)
    for promotion in discounts:
        if (
            not promotion.active
            or (promotion.starts_at and at < promotion.starts_at)
            or (promotion.ends_at and at >= promotion.ends_at)
        ):
            continue
        targets = {item.pk for item in promotion.variants.all()}
        if targets and variant.pk not in targets:
            continue
        if promotion.kind == Discount.Kind.PERCENT:
            effective = (variant.price * (100 - promotion.value) + 50) // 100
        else:
            effective = variant.price - promotion.value
        if 0 < effective < best.effective or (
            effective == best.effective and best.discount_id and promotion.pk < best.discount_id
        ):
            best = Price(variant.price, effective, promotion.pk)
    return best


def price_range(product, *, at=None):
    at = at or timezone.now()
    discounts = list(product.discounts.all())
    prices = [
        effective_price(variant, at=at, discounts=discounts)
        for variant in product.variants.all()
        if variant.active
    ]
    if prices:
        return min(prices, key=lambda p: p.effective), max(prices, key=lambda p: p.effective)
    return None


def purchasable(variant, quantity=1):
    return (
        type(quantity) is int
        and 0 < quantity <= available_quantity(variant)
        and variant.active
        and variant.product.status == Product.Status.PUBLISHED
        and variant.product.selling_enabled
        and not variant.product.development_preview
        and variant.product.primary_category.hierarchy_active()
        and variant.product.images.filter(cover=True).exclude(file="").exists()
        and effective_price(variant).effective > 0
    )


def display_image(product, variant=None):
    gallery = list(product.images.all())
    if variant and variant.product_id == product.pk:
        for image in gallery:
            if image.variant_id == variant.pk:
                return image
    return next((image for image in gallery if image.cover), None)


@transaction.atomic
def reconfigure_variant(product_id, variant_id, values, confirmed):
    """Explicit correction; never merge, delete or transfer a sellable identity."""
    if not confirmed:
        raise ValidationError(gettext("Confirmation of the combination change is required."))
    product = Product.objects.select_for_update().get(pk=product_id)
    if product.status != Product.Status.DRAFT:
        raise ValidationError(gettext("First change the product to draft."))
    variants = list(product.variants.select_for_update())
    variant = next((item for item in variants if item.pk == variant_id), None)
    if variant is None:
        raise ValidationError(gettext("The selected variant does not belong to the product."))
    values = list(values)
    attributes = {value.attribute_id for value in values}
    if len(attributes) != len(values):
        raise ValidationError(gettext("Select only one value for each attribute."))
    configured = set(product.variation_attributes.values_list("pk", flat=True))
    if len(variants) != 1 and attributes != configured:
        raise ValidationError(
            gettext(
                "Converting a product with multiple variants is not permitted; "
                "inventory or identifiers cannot be merged."
            )
        )
    signature = hashlib.sha256(
        ",".join(str(pk) for pk in sorted(value.pk for value in values)).encode()
    ).hexdigest()
    if product.variants.exclude(pk=variant.pk).filter(signature=signature).exists():
        raise ValidationError(gettext("The item combination is duplicated."))
    if attributes and product.kind == Product.Kind.SIMPLE:
        product.reserved_sku = sku_code()
        product.kind = Product.Kind.VARIABLE
    elif not attributes and product.kind == Product.Kind.VARIABLE:
        # Retire only the separate parent code; the explicitly chosen variant remains.
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(%s)", [503103])
        if product.reserved_sku:
            RetiredSKU.objects.get_or_create(code=product.reserved_sku)
        product.reserved_sku = None
        product.kind = Product.Kind.SIMPLE
    product.variation_attributes.set(attributes)
    product.save(update_fields=["kind", "reserved_sku", "updated_at"])
    variant.signature = signature
    variant.save(update_fields=["signature", "updated_at"])
    VariantValue.objects.filter(variant=variant).exclude(value__in=values).delete()
    for value in values:
        VariantValue.objects.get_or_create(variant=variant, value=value)
    return variant


def catalog_product_deletion_blockers(
    product, variants, discounts, images, *, detailed=False, detach_history=False
):
    from apps.cart.models import CartItem, SavedItem
    from apps.orders.models import InventoryReservation, OrderItem
    from apps.reviews.models import Review
    from apps.wishlist.models import WishlistItem

    from .models import AdditionalCategory, ProductImage, Specification, VariationAttribute

    owned = {
        Product: {
            Variant,
            Discount,
            ProductImage,
            Specification,
            VariationAttribute,
            AdditionalCategory,
        },
        Variant: {VariantValue, ProductImage, Discount, Discount.variants.through},
        Discount: {Discount.variants.through},
        ProductImage: set(),
    }
    blockers = []
    if detach_history:
        owned[Product].update({Review, WishlistItem})
        owned[Variant].update({OrderItem, InventoryReservation, CartItem, SavedItem})
        blockers.extend(commercial_deletion_blockers(variants, detailed=detailed))
    for instance in [product, *variants, *discounts, *images]:
        for relation in instance._meta.related_objects:
            if relation.related_model not in owned[type(instance)]:
                count = relation.related_model._base_manager.filter(
                    **{relation.field.name: instance}
                ).count()
                if count:
                    blockers.append(
                        f"{relation.related_model._meta.label}.{relation.field.name}: "
                        f"{count} referencing {instance._meta.label} #{instance.pk}"
                        if detailed
                        else gettext("Deletion is prevented by protected commercial relationships.")
                    )
    # Reject inconsistent cross-product relationships.
    if ProductImage.objects.filter(variant__in=variants).exclude(product=product).exists():
        blockers.append(gettext("The image references another product."))
    if Discount.objects.filter(variants__in=variants).exclude(product=product).exists():
        blockers.append(gettext("The discount references another product."))
    if (
        Discount.variants.through.objects.filter(discount__product=product)
        .exclude(variant__product=product)
        .exists()
    ):
        blockers.append(gettext("The discount references an item from another product."))
    return list(dict.fromkeys(blockers))


def commercial_deletion_blockers(variants, *, detailed=False):
    from django.db.models import Q

    from apps.orders.models import OrderItem

    if not variants:
        return []
    ids = [variant.pk for variant in variants]
    lines = OrderItem.objects.filter(Q(variant_id__in=ids) | Q(reservation__variant_id__in=ids))
    order_ids = sorted(set(lines.values_list("order_id", flat=True)))
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT id FROM unnest(%s::bigint[]) AS orders(id) "
            "WHERE NOT gj_catalog_order_detachable(id)",
            [order_ids],
        )
        unresolved = [row[0] for row in cursor.fetchall()]
    blockers = []
    if unresolved:
        blockers.append(
            gettext(
                "An active order, payment or reservation prevents product deletion. "
                "Resolve the order and payment status in Orders first."
            )
            + (f" Order IDs: {', '.join(map(str, unresolved))}." if detailed else "")
        )
    for line in lines.filter(variant_id__in=ids):
        snapshot = line.snapshot
        if not (
            snapshot.get("title")
            and snapshot.get("sku")
            and snapshot.get("product")
            and str(snapshot.get("variant")) == str(line.variant_id)
        ):
            blockers.append(
                gettext(
                    "Historical information for one order item is incomplete for product deletion."
                )
                + (f" Order item #{line.pk}." if detailed else "")
            )
    return list(dict.fromkeys(blockers))


def check_catalog_product_deletion(product, variants, discounts, images):
    blockers = catalog_product_deletion_blockers(product, variants, discounts, images)
    if blockers:
        raise ValidationError(blockers[0])


@transaction.atomic
def delete_catalog_product(product_id, *, detach_history=False):
    """Delete explicitly owned rows, never external relations or physical files."""
    from django.db.models.deletion import ProtectedError, RestrictedError

    product = Product.objects.select_for_update().get(pk=product_id)
    variants = list(product.variants.select_for_update())
    discounts = list(product.discounts.select_for_update())
    images = list(product.images.select_for_update())
    if detach_history:
        blockers = catalog_product_deletion_blockers(
            product, variants, discounts, images, detach_history=True
        )
        if blockers:
            raise ValidationError(blockers)
        from apps.cart.models import CartItem, SavedItem
        from apps.wishlist.models import WishlistItem

        CartItem.objects.filter(variant__in=variants).delete()
        SavedItem.objects.filter(variant__in=variants).delete()
        WishlistItem.objects.filter(product=product).delete()
    else:
        check_catalog_product_deletion(product, variants, discounts, images)
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(%s)", [503103])
    for code in {product.reserved_sku, *(variant.sku for variant in variants)} - {None, ""}:
        RetiredSKU.objects.get_or_create(code=code)
    try:
        product.images.all().delete()
        product.discounts.all().delete()
        product.variants.all().delete()
        product.delete()
    except (ProtectedError, RestrictedError) as error:
        raise ValidationError(
            gettext("Deletion is prevented by protected relationships.")
        ) from error
    except IntegrityError as error:
        if not detach_history:
            raise
        raise ValidationError(
            gettext(
                "Order information or product dependencies have changed. Deletion did not occur."
            )
        ) from error
    except OperationalError as error:
        if getattr(error.__cause__, "sqlstate", None) not in {"55P03", "40P01"}:
            raise
        raise ValidationError(
            gettext("The order or product is being processed. Try again shortly.")
        ) from error


def available_quantity(variant):
    from apps.orders.services import available

    return available(variant)


def can_restore(actor):
    return (
        actor.is_active
        and actor.is_staff
        and actor.has_perms(("catalog.change_product", "catalog.restore_archived_product"))
    )


@transaction.atomic
def restore_archived_product(product_id, *, actor, expected_version):
    """Restore a confirmed snapshot. Caller scopes object access and logs the operation."""
    from django.core.exceptions import PermissionDenied

    if not can_restore(actor):
        raise PermissionDenied
    product = Product.objects.select_for_update().get(pk=product_id)
    if (
        product.status != Product.Status.ARCHIVED
        or product.updated_at.isoformat() != expected_version
    ):
        raise ValidationError(gettext("Product changed. Reload before restoring."))
    # Incomplete drafts are allowed. Never allocate or resurrect an identifier.
    variants = list(product.variants.values_list("sku", "stock"))
    codes = [sku for sku, _ in variants]
    if product.reserved_sku:
        codes.append(product.reserved_sku)
    if (
        not all(codes)
        or len(codes) != len(set(codes))
        or RetiredSKU.objects.filter(code__in=codes).exists()
        or Variant.objects.filter(sku__in=codes).exclude(product=product).exists()
        or Product.objects.filter(reserved_sku__in=codes).exclude(pk=product.pk).exists()
        or product.images.exclude(variant=None).exclude(variant__product=product).exists()
        or (product.development_preview and any(stock for _, stock in variants))
    ):
        raise ValidationError(
            gettext("Check product codes, image links and preview stock before restoration.")
        )
    product.status = Product.Status.DRAFT
    product.selling_enabled = False
    product.save(update_fields=["status", "selling_enabled", "updated_at"])
    return product
