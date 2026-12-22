from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.translation import gettext as _

from .models import CommercialChange


def record(
    variant,
    kind,
    before,
    after,
    *,
    actor=None,
    reason="",
    source="service",
    order_id=None,
    operation=None,
):
    if before == after:
        return
    if not transaction.get_connection().in_atomic_block:
        raise RuntimeError("Commercial history requires the mutation transaction")
    if not reason.strip() or len(reason) > 250:
        raise ValidationError(_("Enter a reason for the adjustment."))
    return CommercialChange.objects.create(
        variant_id=variant.pk,
        product_id=variant.product_id,
        sku=variant.sku,
        kind=kind,
        before=before,
        after=after,
        delta=after - before,
        reason=reason.strip(),
        source=source,
        actor_id=actor.pk if actor else None,
        order_id=order_id,
        operation=operation,
    )
