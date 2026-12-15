"""Consolidate the audited AWIM taxonomy without changing historical product identities."""

from django.core.management.base import CommandError
from django.db.models.deletion import ProtectedError, RestrictedError

from .departments import DEPARTMENT_KEYS_BY_SLUG, LEGACY_DEPARTMENT_KEYS
from .models import AdditionalCategory, Category, Product


def consolidate_departments(*, dry_run, report):
    categories = list(Category.objects.order_by("pk").select_for_update())
    roots = {
        DEPARTMENT_KEYS_BY_SLUG[category.slug]: category
        for category in categories
        if category.slug in DEPARTMENT_KEYS_BY_SLUG
    }
    if len(roots) != len(DEPARTMENT_KEYS_BY_SLUG) or any(
        category.parent_id or not category.active for category in roots.values()
    ):
        raise CommandError("Expected eight active canonical department roots before consolidation.")

    obsolete = {}
    root_ids = {row.pk for row in roots.values()}
    for category in categories:
        if category.pk in root_ids:
            continue
        key = LEGACY_DEPARTMENT_KEYS.get(category.slug)
        if key is None:
            raise CommandError(
                f"Unmapped category #{category.pk} {category.slug}; review its URL and history."
            )
        obsolete[category.pk] = (category, roots[key])

    report(f"Categories: {len(categories)} before; {len(roots)} after; delete {len(obsolete)}.")
    for category, target in obsolete.values():
        report(
            f"Delete category #{category.pk} {category.slug}; "
            f"consolidate into #{target.pk} {target.slug}."
        )
    if dry_run:
        return roots

    for category, target in obsolete.values():
        Product.objects.filter(primary_category=category).update(primary_category=target)
    for link in AdditionalCategory.objects.filter(category_id__in=obsolete).select_related(
        "product"
    ):
        _, target = obsolete[link.category_id]
        if link.product.primary_category_id != target.pk:
            AdditionalCategory.objects.get_or_create(product_id=link.product_id, category=target)
        link.delete()
    for target in roots.values():
        AdditionalCategory.objects.filter(
            category=target, product__primary_category=target
        ).delete()

    while obsolete:
        parent_ids = {category.parent_id for category, _ in obsolete.values()}
        leaves = [pk for pk in obsolete if pk not in parent_ids]
        if not leaves:
            raise CommandError("Obsolete category ancestry has a cycle; consolidation rolled back.")
        for pk in leaves:
            category, _ = obsolete.pop(pk)
            try:
                category.delete()
            except (ProtectedError, RestrictedError) as error:
                dependencies = ", ".join(
                    sorted({f"{obj._meta.label} #{obj.pk}" for obj in error.args[1]})
                )
                raise CommandError(f"Category #{pk} is protected by {dependencies}.") from error
    if Category.objects.count() != len(roots):
        raise CommandError("Unexpected category count; consolidation rolled back.")
    return roots
