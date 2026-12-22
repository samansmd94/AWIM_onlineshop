"""Read-only diagnostics for a persisted catalog entry."""

from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _

from apps.orders.services import available, with_reserved

from .models import Product, Variant
from .services import validate_publication


def assess_product(pk, *, at=None, show_inventory=False):
    # A bound ModelForm can already have changed its instance during a failed POST.
    product = Product.objects.select_related("primary_category").get(pk=pk)
    archived = product.status == Product.Status.ARCHIVED
    blockers = []
    if archived:
        blockers.append(_("Archived products cannot be edited or published."))
    else:
        try:
            validate_publication(product)
        except ValidationError as error:
            blockers.extend(error.messages)

    # The flag is independent of publication and stock. Product.clean enforces
    # preview restrictions. Only the local copy is used for the proposed value.
    enabled = product.selling_enabled
    try:
        product.selling_enabled = True
        product.clean()
    except ValidationError as error:
        restrictions = error.messages
    else:
        restrictions = []
    finally:
        product.selling_enabled = enabled

    result = {
        "product": product,
        "blockers": blockers,
        "restrictions": restrictions,
        "can_enable": not archived and not restrictions,
        "sku": product.catalog_sku,
        "specifications": product.specification_set.count(),
    }
    warnings = []
    result["warnings"] = warnings
    sku_field = Variant._meta.get_field("sku")
    if product.reserved_sku:
        try:
            sku_field.clean(product.reserved_sku, product)
        except ValidationError as error:
            warnings.extend(error.messages)
    if show_inventory:
        rows = list(with_reserved(product.variants.all(), at=at))
        if not rows and not product.development_preview and not archived:
            warnings.append(_("Enter a base price or add a priced variant."))
        for row in rows:
            if not row.sku:
                warnings.append(_("Check the missing item code in the variant section."))
            for name in ("sku", "price"):
                try:
                    Variant._meta.get_field(name).clean(getattr(row, name), row)
                except ValidationError as error:
                    warnings.extend(error.messages)
        units = sum(available(row) for row in rows if row.active)
        if not product.development_preview and not archived and not units:
            warnings.append(_("No available units. Check active items and reservations."))
        result.update(
            count=len(rows),
            physical=sum(row.stock for row in rows),
            reserved=sum(row.reserved_count for row in rows),
            units=units,
        )
    return result
