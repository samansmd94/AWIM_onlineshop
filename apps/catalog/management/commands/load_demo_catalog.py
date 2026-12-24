from datetime import datetime
from io import BytesIO

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, transaction
from django.utils import timezone
from PIL import Image, ImageDraw

from apps.catalog.models import (
    Attribute,
    AttributeValue,
    Category,
    Discount,
    Product,
    ProductImage,
    Specification,
    Variant,
)
from apps.catalog.services import assign_parent_sku, save_variant, set_status

CATEGORIES = (
    ("necklaces", "گردنبند", 20, "آویز"),
    ("earrings", "گوشواره", 20, "حلقه"),
    ("rings", "انگشتر", 15, "نگین"),
    ("bracelets", "دستبند", 15, "زنجیر"),
    ("anklets", "پابند", 10, "مهره"),
    ("sets", "ست و نیم‌ست", 10, "جفت"),
    ("accessories", "اکسسوری", 10, "سنجاق"),
)
DESIGNS = ("سپیده", "مهتاب", "باران", "سرو", "صدف")
FINISHES = ("براق", "مات", "برس‌خورده", "چکشی")


def illustration(seed):
    image = Image.new("RGB", (480, 360), ("#e5e9e3", "#eee5d9", "#dce9e7")[seed % 3])
    draw = ImageDraw.Draw(image)
    color = ("#9b743e", "#566663", "#865d52")[seed % 3]
    for index in range(1, 4):
        offset = index * (9 + seed % 7)
        draw.ellipse((94 + offset, 38 + offset, 385 - offset, 320 - offset), outline=color, width=3)
    draw.polygon([(240, 128), (288, 180), (240, 232), (192, 180)], outline=color, width=5)
    draw.rectangle((0, 331, 480, 360), fill="#263e35")
    draw.text((172, 339), "DEMO ILLUSTRATION", fill="#ffffff")
    buffer = BytesIO()
    image.save(buffer, "WEBP", quality=83)
    return ContentFile(buffer.getvalue(), name="demo.webp")


class Command(BaseCommand):
    help = "Load 100 original demonstration products without overwriting existing records."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **options):
        if not settings.DEBUG or not getattr(settings, "CATALOG_DEMO_ENABLED", False):
            raise CommandError(
                "Demo catalog loading requires explicitly enabled development settings."
            )
        storage = ProductImage._meta.get_field("file").storage
        written = []
        try:
            with transaction.atomic():
                created, existing = self.load(options["dry_run"], written)
        except Exception as error:
            for name in written:
                try:
                    storage.delete(name)
                except OSError:
                    self.stderr.write("Cleanup failed for a newly generated demo image.")
            if isinstance(error, (IntegrityError, OSError)):
                raise CommandError(
                    "Demo catalog load failed. Database changes were rolled back."
                ) from error
            raise
        action = "Would create" if options["dry_run"] else "Created"
        self.stdout.write(f"{action}: {created}; existing: {existing}; skipped: 0; conflicts: 0.")

    def load(self, dry_run, written):
        plans = [
            (prefix, category, motif, number, f"demo-{prefix}-{number:02d}")
            for prefix, category, count, motif in CATEGORIES
            for number in range(1, count + 1)
        ]
        expected = {key for *_, key in plans}
        existing = dict(Product.objects.filter(demo_key__in=expected).values_list("demo_key", "pk"))
        if (
            Product.objects.filter(demo_key__isnull=False)
            .exclude(demo_key__in=expected)
            .exclude(demo_key__startswith="awim-demo-")
            .exists()
        ):
            raise CommandError("Unexpected demo identifiers exist. Review them before loading.")
        missing = expected - existing.keys()
        if Product.objects.filter(slug__in=missing).exists():
            raise CommandError("A demo product slug is already in use.")
        if dry_run:
            return len(missing), len(existing)
        color, _ = Attribute.objects.get_or_create(key="رنگ", defaults={"name": "رنگ"})
        material, _ = Attribute.objects.get_or_create(key="جنس", defaults={"name": "جنس"})
        colors = [
            AttributeValue.objects.get_or_create(
                attribute=color, key=name, defaults={"name": name}
            )[0]
            for name in ("طلایی", "نقره‌ای")
        ]
        materials = [
            AttributeValue.objects.get_or_create(
                attribute=material, key=name, defaults={"name": name}
            )[0]
            for name in ("استیل", "برنج")
        ]
        size, _ = Attribute.objects.get_or_create(key="سایز", defaults={"name": "سایز"})
        sizes = [
            AttributeValue.objects.get_or_create(attribute=size, key=name, defaults={"name": name})[
                0
            ]
            for name in ("6", "7")
        ]
        for position, (prefix, category_name, motif, number, key) in enumerate(plans):
            if key in existing:
                continue
            category, _ = Category.objects.get_or_create(
                slug=prefix, defaults={"name": category_name}
            )
            if category.parent_id or category.name != category_name or not category.active:
                raise CommandError(f"Demo category conflict: {prefix}")
            title = (
                f"{category_name} {motif} {DESIGNS[(number - 1) % 5]} {FINISHES[(number - 1) // 5]}"
            )
            variable = number % 3 == 0
            product = Product.objects.create(
                title=title,
                slug=key,
                demo_key=key,
                primary_category=category,
                kind=Product.Kind.VARIABLE if variable else Product.Kind.SIMPLE,
                summary=f"نمونهٔ نمایشی طرح {motif} برای استفادهٔ روزمره.",
                description="تصویر این محصول یک تصویرسازی نمایشی است.",
                featured=number % 5 == 0,
            )
            Specification.objects.create(product=product, value=materials[number % 2])
            if variable:
                product.variation_attributes.add(color)
                if prefix == "rings":
                    product.variation_attributes.add(size)
            variants = []
            for index in range(2 if variable else 1):
                values = [colors[index]] if variable else []
                if variable and prefix == "rings":
                    values.append(sizes[index])
                variants.append(
                    save_variant(
                        Variant(
                            product=product,
                            sku=f"AWIM-{prefix}-{number:02d}-{index + 1}",
                            price=140000 + position * 11000 + index * 19000,
                            stock=0 if number % 7 == 0 else 2 if number % 4 == 0 else 16 + index,
                            low_stock_threshold=3,
                        ),
                        values,
                    )
                )
            self.add_image(product, position, written, cover=True)
            if number % 4 == 0:
                self.add_image(product, position + 1, written)
            if variable and number % 2 == 0:
                self.add_image(product, position + 2, written, variant=variants[-1])
            if number % 4 in (0, 1, 2):
                Discount.objects.create(
                    product=product,
                    kind=Discount.Kind.FIXED if number % 4 == 0 else Discount.Kind.PERCENT,
                    value=20000 if number % 4 == 0 else 15,
                    starts_at=datetime(2099, 1, 1, tzinfo=timezone.get_default_timezone())
                    if number % 8 == 1
                    else None,
                    ends_at=datetime(2020, 1, 1, tzinfo=timezone.get_default_timezone())
                    if number % 8 == 2
                    else None,
                )
            assign_parent_sku(product)
            set_status(product.pk, Product.Status.PUBLISHED)
        return len(missing), len(existing)

    @staticmethod
    def add_image(product, seed, written, *, cover=False, variant=None):
        image = ProductImage(product=product, variant=variant, cover=cover, alt=product.title)
        image.file.save("demo.webp", illustration(seed), save=False)
        written.append(image.file.name)
        image.full_clean()
        image.save()
