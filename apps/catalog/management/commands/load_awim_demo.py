from pathlib import Path

from django.conf import settings
from django.contrib.staticfiles.finders import find
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, connection, transaction

from apps.catalog.awim_curated import CURATED
from apps.catalog.awim_demo import FAMILIES, SERIES
from apps.catalog.awim_replacement import load_replacement
from apps.catalog.awim_scenes import SCENES
from apps.catalog.departments import JEWELRY_ROOT, LEGACY_JEWELRY_URLS, obsolete_jewelry_ids
from apps.catalog.flat_categories import consolidate_departments
from apps.catalog.models import (
    Attribute,
    AttributeValue,
    Category,
    Product,
    ProductImage,
    Specification,
    Variant,
    normalized,
)
from apps.catalog.queries import public_products
from apps.catalog.services import (
    assign_parent_sku,
    check_catalog_product_deletion,
    delete_catalog_product,
    save_variant,
    set_status,
)

from .load_demo_catalog import CATEGORIES as LEGACY_CATEGORIES


def option(label, value):
    attribute, _ = Attribute.objects.get_or_create(key=normalized(label), defaults={"name": label})
    return AttributeValue.objects.get_or_create(
        attribute=attribute, key=normalized(value), defaults={"name": value}
    )[0]


class Command(BaseCommand):
    help = "Validate and replace the AWIM catalog in development or testing."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")
        modes = parser.add_mutually_exclusive_group()
        modes.add_argument("--legacy", action="store_true", help="Replay the original fixture.")
        modes.add_argument("--legacy-curated", action="store_true", help="Replay the D.7 fixture.")
        modes.add_argument(
            "--inspect-cleanup", action="store_true", help="Report old demo rows without writing."
        )
        modes.add_argument("--replacement-manifest")
        modes.add_argument("--inspect-flat-categories", action="store_true")
        modes.add_argument("--confirm-flat-categories", action="store_true")
        parser.add_argument("--flat-market", action="store_true")
        parser.add_argument("--confirm-replacement", action="store_true")
        parser.add_argument("--development-preview", action="store_true")
        parser.add_argument("--cleanup-audit", type=Path)

    def handle(self, *args, **options):
        if not getattr(settings, "AWIM_DEMO_IMPORT_ENABLED", False):
            raise CommandError(
                "The AWIM demonstration catalog requires development or testing settings."
            )
        if options["confirm_replacement"] and (
            not options["replacement_manifest"] or options["dry_run"]
        ):
            raise CommandError("Confirmation applies only to a validated manifest execution.")
        if options["replacement_manifest"] and not (
            options["dry_run"] or options["confirm_replacement"]
        ):
            raise CommandError("Run --dry-run before using --confirm-replacement.")
        preview = options["development_preview"]
        audit = options["cleanup_audit"]
        flat = options["flat_market"]
        if flat and (not preview or audit):
            raise CommandError("Use flat market mode with a development preview and no demo audit.")
        if (preview or audit) and not options["replacement_manifest"]:
            raise CommandError("Preview mode and cleanup audit require a replacement manifest.")
        if preview and not (audit or flat):
            raise CommandError("Provide the approved --cleanup-audit for preview replacement.")
        entries = (
            load_replacement(
                options["replacement_manifest"], development_preview=preview, flat_market=flat
            )
            if options["replacement_manifest"]
            else None
        )
        written = []
        storage = ProductImage._meta.get_field("file").storage
        try:
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_advisory_xact_lock(%s)", [503104])
                if options["legacy"]:
                    created, existing = self.load_legacy(options["dry_run"], written)
                elif options["legacy_curated"]:
                    created, existing = self.curate(options["dry_run"], written)
                elif options["inspect_cleanup"]:
                    self.cleanup_plan()
                    return
                elif options["inspect_flat_categories"] or options["confirm_flat_categories"]:
                    if options["confirm_flat_categories"]:
                        self.lock_flat_taxonomy()
                    consolidate_departments(
                        dry_run=not options["confirm_flat_categories"],
                        report=self.stdout.write,
                    )
                    return
                elif flat:
                    created, existing = self.load_flat_market(entries, options["dry_run"], written)
                elif entries is not None:
                    created, existing = self.replace_catalog(
                        entries, options["dry_run"], written, preview=preview, audit=audit
                    )
                else:
                    raise CommandError("Provide --replacement-manifest or use --inspect-cleanup.")
        except Exception as error:
            for filename in written:
                try:
                    storage.delete(filename)
                except OSError:
                    self.stderr.write(
                        "Cleanup failed for a newly written AWIM demonstration image."
                    )
            if isinstance(error, (IntegrityError, ValidationError, OSError)):
                raise CommandError(f"AWIM demo import rolled back: {error}") from error
            raise
        action = "Would create" if options["dry_run"] else "Created"
        self.stdout.write(f"{action}: {created}; existing: {existing}.")

    def lock_flat_taxonomy(self):
        with connection.cursor() as cursor:
            cursor.execute(
                "LOCK TABLE catalog_category, catalog_product IN SHARE ROW EXCLUSIVE MODE"
            )

    def load_flat_market(self, entries, dry_run, written):
        if not dry_run:
            self.lock_flat_taxonomy()
        roots = consolidate_departments(dry_run=dry_run, report=self.stdout.write)
        keys = {f"{Product.PREVIEW_KEY_PREFIX}{row['slug']}" for row in entries}
        products = Product.objects.select_for_update()
        historical = products.exclude(demo_key__in=keys)
        if (
            historical.count() > 7
            or historical.exclude(status=Product.Status.ARCHIVED, selling_enabled=False).exists()
        ):
            raise CommandError(
                "Expected at most seven disabled historical archives and no other products."
            )
        existing = 0
        for row in entries:
            category = roots[row["department"]]
            identifier = f"awim-real-{row['slug']}"
            key = f"{Product.PREVIEW_KEY_PREFIX}{row['slug']}"
            price = row["iranian_price"]["toman"] if row.get("iranian_price") else None
            product = products.filter(demo_key=key).first()
            if product:
                self.verify_existing(product, row, category, identifier, price)
                existing += 1
            elif products.filter(slug=identifier).exists():
                raise CommandError(f"An unrelated product already uses {identifier}.")
            elif not dry_run:
                self.create_real_product(row, category, identifier, key, price, written)
        if not dry_run and (
            public_products().count() != len(entries) or public_products(available=True).exists()
        ):
            raise CommandError(
                "Unexpected public or purchasable product count; import rolled back."
            )
        return len(entries) - existing, existing

    def old_demo_keys(self):
        former = {
            f"awim-demo-{department}-{index:02d}"
            for department in FAMILIES
            for index in range(1, len(FAMILIES[department]) * len(SERIES) + 1)
        }
        former.update(
            f"demo-{slug}-{index:02d}"
            for slug, _, count, _ in LEGACY_CATEGORIES
            for index in range(1, count + 1)
        )
        return former

    def cleanup_plan(self, replacement_keys=()):
        previous = self.old_demo_keys()
        previous.update(
            f"awim-demo-d7-{department}-{concept.key}"
            for department, concepts in CURATED.items()
            for concept in concepts
        )
        products = (
            Product.objects.select_for_update().filter(demo_key__in=previous).order_by("demo_key")
        )
        disposable, protected = [], []
        for product in products.iterator():
            if product.slug != product.demo_key:
                raise CommandError(f"Demo provenance requires manual review: {product.demo_key}")
            try:
                check_catalog_product_deletion(
                    product,
                    list(product.variants.all()),
                    list(product.discounts.all()),
                    list(product.images.all()),
                )
            except ValidationError as error:
                protected.append(product)
                self.stdout.write(f"Archive/retain {product.demo_key}: {'; '.join(error.messages)}")
            else:
                disposable.append(product)
                self.stdout.write(f"Delete {product.demo_key}")
        other = Product.objects.exclude(demo_key__in=previous | set(replacement_keys))
        public_other = set(
            public_products().filter(pk__in=other.values("pk")).values_list("pk", flat=True)
        )
        outside = {
            f"Outside cleanup: #{product.pk} {product.slug}; "
            f"status={product.status}; public={product.pk in public_other}; "
            f"variants={product.variants.count()}; images={product.images.count()}."
            for product in other.order_by("pk")
        }
        for line in sorted(outside):
            self.stdout.write(line)
        self.stdout.write(
            f"Plan: delete {len(disposable)}; archive/retain {len(protected)}; "
            f"{len(public_other)} other public products. Existing media files are retained."
        )
        return disposable, protected, public_other, outside

    def verify_cleanup_audit(self, audit, disposable, protected, outside, complete):
        expected_delete, expected_protected, expected_outside = set(), set(), set()
        for line in audit.read_text(encoding="utf-8").splitlines():
            if line.startswith("Delete "):
                expected_delete.add(line.removeprefix("Delete ").strip())
            elif line.startswith("Archive/retain "):
                expected_protected.add(line.removeprefix("Archive/retain ").split(":", 1)[0])
            elif line.startswith("Outside cleanup: "):
                expected_outside.add(
                    line.replace(
                        " BangleBright; status=published; public=True;",
                        " BangleBright; status=archived; public=False;",
                    )
                    if complete
                    else line
                )
        actual_delete = {product.demo_key for product in disposable}
        actual_protected = {product.demo_key for product in protected}
        if (
            actual_protected != expected_protected
            or actual_delete != (set() if complete else expected_delete)
            or outside != expected_outside
        ):
            raise CommandError("Cleanup differs from the approved dependency audit.")

    def consolidate_jewelry(self):
        categories = list(Category.objects.order_by("pk").select_for_update())
        retired = Category.objects.filter(pk__in=obsolete_jewelry_ids(categories))
        retired.update(active=False)
        deleted = 0
        while True:
            unreferenced = retired.filter(
                slug__in=LEGACY_JEWELRY_URLS,
                children__isnull=True,
                product__isnull=True,
                additionalcategory__isnull=True,
            )
            count, _ = unreferenced.delete()
            if not count:
                break
            deleted += count
        self.stdout.write(f"Jewelry categories: deleted {deleted}; retained {retired.count()}.")

    def replace_catalog(self, entries, dry_run, written, *, preview, audit):
        prefix = Product.PREVIEW_KEY_PREFIX if preview else "awim-real-"
        keys = {f"{prefix}{row['slug']}" for row in entries}
        existing_keys = Product.objects.filter(demo_key__in=keys).count()
        disposable, protected, public_other, outside = self.cleanup_plan(keys)
        bangle = None
        if preview:
            self.verify_cleanup_audit(audit, disposable, protected, outside, existing_keys == 40)
            bangle = (
                Product.objects.select_for_update()
                .filter(slug="BangleBright", demo_key__isnull=True)
                .first()
            )
            if bangle and bangle.pk in public_other:
                self.stdout.write(
                    "Archive/retain BangleBright: owner-approved preview disposition."
                )
                public_other.remove(bangle.pk)
        if public_other:
            raise CommandError("Review the other public products before replacing the catalog.")
        root = None
        if preview and not dry_run:
            root, _ = Category.objects.get_or_create(
                slug=JEWELRY_ROOT,
                defaults={"name": "زیورآلات"},
            )
            if root.parent_id or not root.active:
                raise CommandError("Jewelry root is inactive or has a parent.")
        existing = 0
        for row in entries:
            department, child = row["department"], row["category"]
            flat = preview and department == "jewelry"
            if flat:
                if child != JEWELRY_ROOT:
                    raise CommandError("Preview jewelry must use the flat jewelry parent category.")
                category = (
                    root
                    or Category.objects.filter(
                        slug=JEWELRY_ROOT, active=True, parent__isnull=True
                    ).first()
                )
            else:
                if department == "jewelry" and child not in {
                    slug for slug, _, _, _ in LEGACY_CATEGORIES
                }:
                    raise CommandError(f"Unknown jewelry category: {child}")
                category = self.curated_category(department, child, dry_run)
            if category is None and department != "jewelry" and not (preview and dry_run):
                raise CommandError("Apply the pending catalog taxonomy migrations first.")
            identifier = f"awim-real-{row['slug']}"
            key = f"{prefix}{row['slug']}"
            price = row["iranian_price"]["toman"] if row.get("iranian_price") else None
            product = Product.objects.select_for_update().filter(demo_key=key).first()
            if product:
                self.verify_existing(product, row, category, identifier, price)
                existing += 1
            elif Product.objects.filter(slug=identifier).exists():
                raise CommandError(f"An unrelated product already uses {identifier}.")
            elif not dry_run:
                self.create_real_product(row, category, identifier, key, price, written)
        if not dry_run:
            for product in [*protected, *([bangle] if bangle else [])]:
                if product.status != Product.Status.ARCHIVED:
                    set_status(product.pk, Product.Status.ARCHIVED)
            for product in disposable:
                delete_catalog_product(product.pk)
            if root:
                self.consolidate_jewelry()
            if public_products().count() != 40:
                raise CommandError(
                    "Expected exactly forty public products; replacement rolled back."
                )
        return len(entries) - existing, existing

    def verify_existing(self, product, row, category, identifier, price):
        expected_variants = [(price, identifier.upper(), True, 0)] if price is not None else []
        if (
            product.slug != identifier
            or product.title != row["title"]
            or product.primary_category_id != getattr(category, "pk", None)
            or product.status != Product.Status.PUBLISHED
            or product.selling_enabled
            or product.catalog_sku != identifier.upper()
            or list(product.variants.values_list("price", "sku", "active", "stock"))
            != expected_variants
            or product.images.count() != len(row["gallery"])
            or not product.images.filter(cover=True).exclude(file="").exists()
        ):
            raise CommandError(f"Existing replacement product requires review: {identifier}.")

    def create_real_product(self, row, category, identifier, key, price, written):
        product = Product.objects.create(
            title=row["title"],
            slug=identifier,
            demo_key=key,
            primary_category=category,
            summary=row["summary"],
            description=row["description"],
            selling_enabled=False,
        )
        for name, value in {
            **row["specifications"],
            "برند یا تأمین‌کننده": row["brand_or_supplier"],
            "مدل": row["model"],
        }.items():
            Specification.objects.create(product=product, value=option(name, value))
        if price is None:
            assign_parent_sku(product, manual=identifier.upper())
        else:
            save_variant(Variant(product=product, sku=identifier.upper(), price=price, stock=0), [])
        for position, photo in enumerate(row["gallery"]):
            source = photo["local_path"]
            image = ProductImage(
                product=product,
                cover=position == 0,
                position=position,
                alt=photo["alt"],
            )
            image.file.save(
                f"{identifier}{source.suffix}", ContentFile(source.read_bytes()), save=False
            )
            written.append(image.file.name)
            image.save()
        set_status(product.pk, Product.Status.PUBLISHED)

    def curate(self, dry_run, written):
        archived = list(
            Product.objects.select_for_update()
            .filter(demo_key__in=self.old_demo_keys())
            .exclude(status=Product.Status.ARCHIVED)
            .order_by("demo_key")
        )
        plans = [
            (department, concept, f"awim-demo-d7-{department}-{concept.key}")
            for department, concepts in CURATED.items()
            for concept in concepts
        ]
        identities = {identifier for _, _, identifier in plans}
        existing = {
            product.demo_key: product
            for product in Product.objects.select_for_update().filter(demo_key__in=identities)
        }
        if Product.objects.filter(slug__in=identities - existing.keys()).exists():
            raise CommandError("A curated product slug is already in use.")
        if any(product.slug != product.demo_key for product in [*archived, *existing.values()]):
            raise CommandError("A demo identity and slug differ. Review ownership before curation.")
        categories = {
            (department, child): self.curated_category(department, child, dry_run)
            for department, child in sorted(
                {(department, concept.category) for department, concept, _ in plans}
            )
        }
        for department, concept, identifier in plans:
            category = categories[department, concept.category]
            product = existing.get(identifier)
            if product and (
                product.primary_category_id != getattr(category, "pk", None)
                or product.selling_enabled
                or product.status != Product.Status.PUBLISHED
            ):
                raise CommandError(f"Existing curated product requires review: {identifier}.")
            source = find(f"awim/storefront/{concept.image}.webp")
            if not source:
                raise CommandError(f"Missing curated artwork: {concept.image}.webp")
            if not dry_run and not product:
                self.create_concept(category, identifier, concept, Path(source), written)

        action = "Would archive" if dry_run else "Archived"
        self.stdout.write(f"{action}: {len(archived)}.")
        for product in archived:
            if not dry_run:
                set_status(product.pk, Product.Status.ARCHIVED)
            self.stdout.write(f"  {product.demo_key}")
        return len(plans) - len(existing), len(existing)

    def curated_category(self, department, child, dry_run):
        if department != "jewelry":
            category = Category.objects.filter(
                slug=f"awim-{department}-{child}",
                active=True,
                parent__slug=f"awim-{department}",
                parent__active=True,
            ).first()
            if category is None:
                message = f"Missing active category awim-{department}-{child}; check migrations."
                if not dry_run:
                    raise CommandError(message)
                self.stdout.write(message)
            return category
        label = next(name for slug, name, _, _ in LEGACY_CATEGORIES if slug == child)
        category = Category.objects.filter(slug=child).first()
        if category and (category.parent_id or not category.active):
            raise CommandError(f"Existing jewelry category requires review: {child}.")
        if category is None and not dry_run:
            category = Category.objects.create(slug=child, name=label)
        return category

    def create_concept(self, category, identifier, concept, source, written):
        product = Product.objects.create(
            title=concept.title,
            slug=identifier,
            demo_key=identifier,
            primary_category=category,
            summary=concept.description,
            description=(
                f"{concept.description} این طرح و تصویر ساختگی برای نمایش کاتالوگ آویم است. "
                "قیمت نمونهٔ نمایشی است و کالا امکان خرید ندارد."
            ),
            selling_enabled=False,
        )
        Specification.objects.create(
            product=product, value=option(concept.attribute, concept.value)
        )
        save_variant(Variant(product=product, sku=identifier.upper(), price=100000, stock=0), [])
        detail = source.with_name(f"{source.stem}-detail.webp")
        for position, path in enumerate((source, detail)):
            if not path.is_file():
                continue
            label = "جزئیات" if position else "نمای استودیویی"
            image = ProductImage(
                product=product,
                cover=position == 0,
                position=position,
                alt=f"{label} {concept.title}",
            )
            image.file.save(f"{identifier}.webp", ContentFile(path.read_bytes()), save=False)
            written.append(image.file.name)
            image.save()
        set_status(product.pk, Product.Status.PUBLISHED)

    def load_legacy(self, dry_run, written):
        created = existing = 0
        for position, (department, label, _, _) in enumerate(SCENES, start=1):
            slug = f"awim-demo-{department}"
            category = Category.objects.filter(slug=slug).first()
            if category and (
                category.parent_id
                or not category.active
                or category.name != label
                or category.description != "دپارتمان کاتالوگ نمایشی آویم"
            ):
                raise CommandError(f"Unrelated or incompatible category already uses {slug}.")
            if category is None and not dry_run:
                category = Category.objects.create(
                    slug=slug,
                    name=label,
                    description="دپارتمان کاتالوگ نمایشی آویم",
                    position=position * 10,
                )
            for family_index, family in enumerate(FAMILIES[department], start=1):
                images = self.images(department, family_index)
                for index, series in enumerate(SERIES, start=1):
                    number = (family_index - 1) * len(SERIES) + index
                    identifier = f"{slug}-{number:02d}"
                    if Product.objects.filter(demo_key=identifier).exists():
                        existing += 1
                        continue
                    if Product.objects.filter(slug=identifier).exists():
                        raise CommandError(f"An unrelated product already uses {identifier}.")
                    if not dry_run:
                        self.create_product(
                            category, identifier, family, series, index, images, written
                        )
                    created += 1
        return created, existing

    def images(self, department, family_index):
        base = f"awim/storefront/demo/{department}-{family_index}"
        sources = []
        for suffix in (".webp", "-detail.webp"):
            target = find(base + suffix)
            if not target:
                raise CommandError(f"Missing studio artwork: {base}{suffix}")
            sources.append(Path(target).read_bytes())
        return sources

    def create_product(self, category, identifier, family, series, index, sources, written):
        label, summary, spec_label, spec_value, variant_label, values, price = family
        variable = bool(values) and index % 2 == 0
        sku = identifier.upper()
        product = Product.objects.create(
            title=f"{label} مدل {series}",
            slug=identifier,
            demo_key=identifier,
            primary_category=category,
            summary=f"{summary}. نمونهٔ غیرتجاری آویم.",
            description=(
                f"طرح {series}: {summary}. "
                "عکس، قیمت و موجودی برای نمایش کاتالوگ هستند و امکان خرید وجود ندارد."
            ),
            kind=Product.Kind.VARIABLE if variable else Product.Kind.SIMPLE,
            featured=index == 1,
            selling_enabled=False,
        )
        Specification.objects.create(product=product, value=option(spec_label, spec_value))
        if variant_label and not variable:
            Specification.objects.create(product=product, value=option(variant_label, values[0]))
        if variable:
            options = [option(variant_label, value) for value in values]
            product.variation_attributes.add(options[0].attribute)
            assign_parent_sku(product, manual=sku)
            variants = [
                (f"{sku}-{number}", [value]) for number, value in enumerate(options, start=1)
            ]
        else:
            variants = [(sku, [])]
        for offset, (code, selected) in enumerate(variants):
            save_variant(
                Variant(
                    product=product,
                    sku=code,
                    price=price + index * 19000 + offset * 45000,
                    stock=9 + index + offset,
                    low_stock_threshold=3,
                    position=offset,
                ),
                selected,
            )
        for position, source in enumerate(sources):
            alt = f"{'نمای نزدیک' if position else 'نمای استودیویی'} {label}"
            image = ProductImage(product=product, cover=position == 0, position=position, alt=alt)
            image.file.save(f"{identifier}.webp", ContentFile(source), save=False)
            written.append(image.file.name)
            image.save()
        return set_status(product.pk, Product.Status.PUBLISHED)
