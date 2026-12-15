from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.db.models import Count
from django.db.models.deletion import ProtectedError, RestrictedError

from apps.catalog.departments import (
    DEPARTMENTS,
    FORMER_JEWELRY_ROOT,
    JEWELRY_ROOT,
    LEGACY_JEWELRY_URLS,
    obsolete_jewelry_ids,
)
from apps.catalog.models import AdditionalCategory, Category, Product
from apps.catalog.queries import public_products
from apps.catalog.services import catalog_product_deletion_blockers, delete_catalog_product


class Command(BaseCommand):
    help = "Audit or empty the AWIM development catalog while preserving historical references."

    def add_arguments(self, parser):
        mode = parser.add_mutually_exclusive_group(required=True)
        mode.add_argument("--dry-run", action="store_true")
        mode.add_argument("--confirm-reset", action="store_true")
        parser.add_argument("--legacy-history", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        mode = settings.SETTINGS_MODULE
        if mode not in {"config.settings.development", "config.settings.testing"}:
            raise CommandError("Catalog reset is restricted to development and test settings.")
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_database()")
            database = cursor.fetchone()[0]
            if mode == "config.settings.development" and database != "green_jewelry":
                raise CommandError("Expected the original green_jewelry development database.")
            if mode == "config.settings.testing" and not database.startswith("test_"):
                raise CommandError("Test settings must use a test database.")
            if options["confirm_reset"]:
                cursor.execute(
                    "LOCK TABLE catalog_category, catalog_product IN SHARE ROW EXCLUSIVE MODE"
                )
        self.stdout.write(f"Database: {database}")
        self.report_counts("Before")
        if options["legacy_history"]:
            self.purge_legacy_history(options["confirm_reset"])
            return

        categories = list(Category.objects.order_by("pk"))
        obsolete = obsolete_jewelry_ids(categories, preserve_former_root=True)
        root = next((row for row in categories if row.slug == JEWELRY_ROOT), None)
        if root is None:
            root = next((row for row in categories if row.slug == FORMER_JEWELRY_ROOT), None)
        self.stdout.write(
            f"Jewelry parent: {root.pk if root else 'create'}; obsolete: {len(obsolete)}"
        )
        for category in categories:
            if category.pk in obsolete:
                self.stdout.write(f"Consolidate jewelry category #{category.pk} {category.slug}")

        deletable, protected = [], []
        products = Product.objects.order_by("pk").prefetch_related(
            "variants", "discounts", "images"
        )
        for product in products:
            reasons = catalog_product_deletion_blockers(
                product,
                list(product.variants.all()),
                list(product.discounts.all()),
                list(product.images.all()),
                detailed=True,
            )
            if reasons:
                protected.append(product.pk)
                self.stdout.write(f"Retain #{product.pk} {product.slug}: {'; '.join(reasons)}")
            else:
                deletable.append(product.pk)
                self.stdout.write(f"Delete #{product.pk} {product.slug}")
        self.stdout.write(f"Plan: delete {len(deletable)}; archive and disable {len(protected)}.")
        if options["dry_run"]:
            return

        other_roots = {f"awim-{item.key}" for item in DEPARTMENTS if item.key != "jewelry"}
        active_roots = set(
            Category.objects.filter(active=True, parent__isnull=True).values_list("slug", flat=True)
        )
        if other_roots - active_roots:
            raise CommandError(
                "Expected seven active canonical department roots before reset. "
                "Apply the catalog migrations and review inactive departments."
            )

        for pk in deletable:
            delete_catalog_product(pk)
        Product.objects.filter(pk__in=protected).update(
            status=Product.Status.ARCHIVED, selling_enabled=False
        )
        if root is None:
            root = Category.objects.create(slug=JEWELRY_ROOT, name="زیورآلات")
        elif root.slug != JEWELRY_ROOT or root.parent_id is not None or not root.active:
            root.slug = JEWELRY_ROOT
            root.parent = None
            root.active = True
            root.save(update_fields=["slug", "parent", "active", "updated_at"])
        self.consolidate_jewelry(root, obsolete)
        if Product.objects.exclude(
            pk__in=protected, status=Product.Status.ARCHIVED, selling_enabled=False
        ).exists() or Product.objects.count() != len(protected):
            raise CommandError("Unexpected product state. The reset rolled back.")
        self.report_counts("After")

    def purge_legacy_history(self, execute):
        slugs = {
            "demo-necklaces-19",
            "demo-necklaces-20",
            "demo-earrings-19",
            "demo-rings-13",
            "demo-accessories-09",
            "demo-accessories-10",
            "BangleBright",
        }
        legacy = Product.objects.select_for_update().filter(slug__in=slugs).order_by("pk")
        if legacy.exclude(status=Product.Status.ARCHIVED, selling_enabled=False).exists():
            raise CommandError("Expected only disabled archived legacy products.")
        deleted = 0
        for product in legacy:
            blockers = catalog_product_deletion_blockers(
                product,
                list(product.variants.all()),
                list(product.discounts.all()),
                list(product.images.all()),
                detailed=True,
                detach_history=True,
            )
            if blockers:
                self.stdout.write(f"Retain #{product.pk} {product.slug}: {'; '.join(blockers)}")
                continue
            self.stdout.write(
                f"{'Delete' if execute else 'Would delete'} #{product.pk} {product.slug}"
            )
            if execute:
                delete_catalog_product(product.pk, detach_history=True)
            deleted += 1
        self.stdout.write(f"{'Deleted' if execute else 'Eligible'}: {deleted}.")
        if execute:
            self.report_counts("After")

    def consolidate_jewelry(self, root, obsolete):
        Product.objects.filter(primary_category_id__in=obsolete).update(primary_category=root)
        for link in AdditionalCategory.objects.filter(category_id__in=obsolete).iterator():
            if link.product.primary_category_id != root.pk:
                AdditionalCategory.objects.get_or_create(product_id=link.product_id, category=root)
            link.delete()
        AdditionalCategory.objects.filter(category=root, product__primary_category=root).delete()

        retired = Category.objects.filter(pk__in=obsolete)
        retired.update(active=False)
        deleted = 0
        while True:
            leaves = list(retired.filter(children__isnull=True, slug__in=LEGACY_JEWELRY_URLS))
            removed = 0
            for leaf in leaves:
                try:
                    leaf.delete()
                except (ProtectedError, RestrictedError) as error:
                    self.stdout.write(
                        f"Retain category #{leaf.pk} {leaf.slug}: "
                        f"{', '.join(sorted({obj._meta.label for obj in error.args[1]}))}"
                    )
                else:
                    removed += 1
            if not removed:
                break
            deleted += removed
        for category in retired:
            children = ", ".join(category.children.values_list("slug", flat=True))
            if children:
                self.stdout.write(
                    f"Retain category #{category.pk} {category.slug}: children {children}"
                )
            elif category.slug not in LEGACY_JEWELRY_URLS:
                self.stdout.write(
                    f"Retain category #{category.pk} {category.slug}: legacy URL redirect"
                )
        self.stdout.write(
            f"Jewelry categories deleted: {deleted}; inactive retained: {retired.count()}."
        )

    def report_counts(self, label):
        statuses = dict(
            Product.objects.values("status").annotate(n=Count("pk")).values_list("status", "n")
        )
        self.stdout.write(
            f"{label}: total={sum(statuses.values())}; public={public_products().count()}; "
            f"purchasable={public_products(available=True).count()}; "
            f"archived={statuses.get(Product.Status.ARCHIVED, 0)}; "
            f"draft={statuses.get(Product.Status.DRAFT, 0)}."
        )
