import hashlib
from dataclasses import dataclass

from django.core.exceptions import ValidationError
from django.db import IntegrityError, OperationalError, connection, transaction
from django.utils import timezone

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
                code = f"GJ-{cursor.fetchone()[0]:06d}"
            Variant._meta.get_field("sku").clean(code, None)
            used_by_parent = Product.objects.filter(reserved_sku=code).exclude(pk=allow_product)
            if (
                not used_by_parent.exists()
                and not Variant.objects.filter(sku=code).exists()
                and not RetiredSKU.objects.filter(pk=code).exists()
            ):
                return code
            if manual:
                raise ValidationError("شناسهٔ کالا تکراری است.")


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
def save_variant(variant, values):
    product = Product.objects.select_for_update().get(pk=variant.product_id)
    if product.status == Product.Status.ARCHIVED:
        raise ValidationError("محصول بایگانی‌شده قابل تغییر نیست.")
    if product.development_preview and (variant.stock or product.selling_enabled):
        raise ValidationError("پیش‌نمایش توسعه نباید فروش یا موجودی داشته باشد.")
    values = list(values)
    attribute_ids = [value.attribute_id for value in values]
    configured = set(product.variation_attributes.values_list("pk", flat=True))
    expected = configured if product.kind == Product.Kind.VARIABLE else set()
    if len(set(attribute_ids)) != len(attribute_ids) or set(attribute_ids) != expected:
        raise ValidationError("برای هر ویژگی تنوع محصول دقیقاً یک مقدار انتخاب کنید.")
    if product.kind == Product.Kind.VARIABLE and not values:
        raise ValidationError("ابتدا ویژگی‌های تنوع محصول را مشخص کنید.")
    variant.signature = hashlib.sha256(
        ",".join(str(pk) for pk in sorted(value.pk for value in values)).encode()
    ).hexdigest()
    editing = bool(variant.pk)
    if editing:
        existing = Variant.objects.select_for_update().get(pk=variant.pk)
        if existing.product_id != product.pk or existing.signature != variant.signature:
            raise ValidationError("محصول و ترکیب کالای موجود قابل تغییر نیست.")
        variant.sku = existing.sku
        variant.stock = existing.stock
        if product.status == Product.Status.PUBLISHED and existing.active and not variant.active:
            if not product.variants.filter(active=True).exclude(pk=variant.pk).exists():
                raise ValidationError("محصول منتشرشده باید کالای فعال داشته باشد.")
    elif product.status != Product.Status.DRAFT:
        raise ValidationError("افزودن کالا فقط در وضعیت پیش‌نویس ممکن است.")
    if not editing:
        shared = product.reserved_sku if product.kind == Product.Kind.SIMPLE else None
        variant.sku = sku_code(shared or variant.sku, allow_product=product.pk if shared else None)
    variant.full_clean(exclude={"sku"})
    try:
        with transaction.atomic():
            variant.save()
    except IntegrityError as error:
        raise ValidationError("شناسه یا ترکیب کالا تکراری است.") from error
    if not editing:
        VariantValue.objects.bulk_create(
            VariantValue(variant=variant, value=value) for value in values
        )
        if shared:
            Product.objects.filter(pk=product.pk).update(reserved_sku=None)
    return variant


@transaction.atomic
def adjust_stock(variant_id, *, delta=None, quantity=None):
    if (delta is None) == (quantity is None):
        raise ValidationError("فقط یک مقدار تغییر یا موجودی نهایی وارد کنید.")
    value = quantity if delta is None else delta
    if type(value) is not int:
        raise ValidationError("موجودی باید عدد صحیح باشد.")
    variant = Variant.objects.select_for_update().get(pk=variant_id)
    stock = quantity if delta is None else variant.stock + delta
    if variant.product.development_preview and stock:
        raise ValidationError("پیش‌نمایش توسعه نباید موجودی داشته باشد.")
    if not 0 <= stock <= 2147483647:
        raise ValidationError("موجودی خارج از محدودهٔ مجاز است.")
    from apps.orders.services import reserved

    if stock < reserved(variant.pk):
        raise ValidationError("موجودی کمتر از رزرو فعال است.")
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
        errors["title"] = "نام محصول برای انتشار لازم است."
    if not product.slug:
        errors["slug"] = "نامک برای انتشار لازم است."
    if not product.primary_category.hierarchy_active():
        errors["primary_category"] = "دسته و والدهای آن باید فعال باشند."
    if not product.images.filter(cover=True).exclude(file="").exists():
        errors["images"] = "تصویر اصلی برای انتشار لازم است. فایل تصویر را دوباره انتخاب کنید."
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
            raise ValidationError("پیش‌نمایش باید شناسه داشته باشد و نباید موجودی داشته باشد.")
        return
    variants = list(product.variants.prefetch_related("values__attribute"))
    active = [variant for variant in variants if variant.active]
    if not active or (product.kind == Product.Kind.SIMPLE and len(variants) != 1):
        raise ValidationError("ترکیب کالاهای قابل فروش برای انتشار معتبر نیست.")
    attributes = set(product.variation_attributes.values_list("pk", flat=True))
    if (product.kind == Product.Kind.VARIABLE) != bool(attributes):
        raise ValidationError("ویژگی‌های تنوع با نوع محصول سازگار نیست.")
    for variant in variants:
        assigned = [value.attribute_id for value in variant.values.all()]
        if set(assigned) != attributes or len(assigned) != len(attributes):
            raise ValidationError("ترکیب ویژگی‌های کالا با محصول سازگار نیست.")


@transaction.atomic
def set_status(product_id, status):
    product = Product.objects.select_for_update().get(pk=product_id)
    if status not in Product.Status.values or product.status == Product.Status.ARCHIVED:
        raise ValidationError("تغییر وضعیت این محصول مجاز نیست.")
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
        raise ValidationError("تأیید تغییر ترکیب الزامی است.")
    product = Product.objects.select_for_update().get(pk=product_id)
    if product.status != Product.Status.DRAFT:
        raise ValidationError("ابتدا محصول را به پیش‌نویس تغییر دهید.")
    variants = list(product.variants.select_for_update())
    variant = next((item for item in variants if item.pk == variant_id), None)
    if variant is None:
        raise ValidationError("تنوع انتخاب‌شده متعلق به محصول نیست.")
    values = list(values)
    attributes = {value.attribute_id for value in values}
    if len(attributes) != len(values):
        raise ValidationError("برای هر ویژگی فقط یک مقدار انتخاب کنید.")
    configured = set(product.variation_attributes.values_list("pk", flat=True))
    if len(variants) != 1 and attributes != configured:
        raise ValidationError("تبدیل محصول دارای چند تنوع مجاز نیست؛ موجودی یا شناسه ادغام نمی‌شود.")
    signature = hashlib.sha256(
        ",".join(str(pk) for pk in sorted(value.pk for value in values)).encode()
    ).hexdigest()
    if product.variants.exclude(pk=variant.pk).filter(signature=signature).exists():
        raise ValidationError("ترکیب کالا تکراری است.")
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
                        else "حذف به دلیل وجود روابط تجاری محافظت‌شده مجاز نیست."
                    )
    # Reject inconsistent cross-product relationships.
    if ProductImage.objects.filter(variant__in=variants).exclude(product=product).exists():
        blockers.append("تصویر وابسته به محصول دیگری است.")
    if Discount.objects.filter(variants__in=variants).exclude(product=product).exists():
        blockers.append("تخفیف وابسته به محصول دیگری است.")
    if (
        Discount.variants.through.objects.filter(discount__product=product)
        .exclude(variant__product=product)
        .exists()
    ):
        blockers.append("تخفیف به کالای محصول دیگری وابسته است.")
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
            "سفارش، پرداخت یا رزرو فعال مانع حذف محصول است. "
            "ابتدا وضعیت سفارش و پرداخت را از بخش سفارش‌ها تعیین تکلیف کنید."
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
                "اطلاعات تاریخی یکی از اقلام سفارش برای حذف محصول کامل نیست."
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
        raise ValidationError("حذف به دلیل وجود روابط محافظت‌شده مجاز نیست.") from error
    except IntegrityError as error:
        if not detach_history:
            raise
        raise ValidationError(
            "اطلاعات سفارش یا وابستگی‌های محصول تغییر کرده است. حذف انجام نشد."
        ) from error
    except OperationalError as error:
        if getattr(error.__cause__, "sqlstate", None) not in {"55P03", "40P01"}:
            raise
        raise ValidationError(
            "سفارش یا محصول در حال پردازش است. کمی بعد دوباره تلاش کنید."
        ) from error


def available_quantity(variant):
    from apps.orders.services import available

    return available(variant)
