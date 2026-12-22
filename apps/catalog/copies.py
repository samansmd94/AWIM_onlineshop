"""Duplicate saved catalog content only. Storage cleanup surrounds the commit."""

import logging
from uuid import uuid4

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.translation import gettext as _

from .images import optimized_image
from .models import Product, ProductImage, Specification, Variant
from .services import assign_parent_sku, save_variant


def duplicate_product(pk, *, nonce=None, version=None, on_created=None, already_used=None):
    nonce = nonce or uuid4()
    files = []
    try:
        with transaction.atomic(durable=True):
            source = Product.objects.select_for_update().get(pk=pk)
            slug = f"copy-{nonce.hex}"
            if (
                (already_used and already_used())
                or (version and source.updated_at.isoformat() != version)
                or Product.objects.filter(slug=slug).exists()
            ):
                raise ValidationError(_("Already copied or changed. Reload the source."))
            fields = (
                "title",
                "title_en",
                "summary",
                "summary_en",
                "description",
                "description_en",
                "seo_title",
                "seo_title_en",
                "seo_description",
                "seo_description_en",
                "kind",
                "primary_category_id",
            )
            copy = Product.objects.create(
                **{key: getattr(source, key) for key in fields},
                slug=slug,
                status=Product.Status.DRAFT,
                selling_enabled=False,
                demo_key=Product.PREVIEW_KEY_PREFIX + nonce.hex[:26]
                if source.development_preview
                else None,
            )
            assign_parent_sku(copy)
            copy.categories.set(source.categories.all())
            copy.variation_attributes.set(source.variation_attributes.all())
            Specification.objects.bulk_create(
                Specification(product=copy, value_id=row.value_id)
                for row in source.specification_set.all()
            )
            mapping = {}
            for row in source.variants.prefetch_related("values"):
                mapping[row.pk] = save_variant(
                    Variant(
                        product=copy,
                        price=row.price,
                        stock=0,
                        active=row.active,
                        low_stock_threshold=row.low_stock_threshold,
                        position=row.position,
                    ),
                    row.values.all(),
                )
            for image in source.images.all():
                item = ProductImage(
                    product=copy,
                    variant=mapping[image.variant_id] if image.variant_id else None,
                    cover=image.cover,
                    position=image.position,
                    alt=image.alt,
                    alt_en=image.alt_en,
                )
                with image.file.open("rb") as original:
                    content = optimized_image(original)
                item.file.save(content.name, content, save=False)
                files.append((item.file.storage, item.file.name))
                item.full_clean()
                item.save()
            copy.refresh_from_db()
            if on_created:
                on_created(copy)
            return copy
    except Exception:
        for storage, name in files:
            try:
                storage.delete(name)
            except OSError:
                logging.getLogger(__name__).error("Catalog copy storage cleanup failed")
        raise
