from django.db import transaction
from django.shortcuts import get_object_or_404

from .models import User


@transaction.atomic
def save_address(owner, form):
    User.objects.select_for_update().get(pk=owner.pk)
    addresses = owner.addresses.all()
    address = form.save(commit=False)
    if address.pk:
        get_object_or_404(addresses, pk=address.pk)
    address.owner = owner
    others = addresses.exclude(pk=address.pk)
    if address.is_default or not others.filter(is_default=True).exists():
        others.filter(is_default=True).update(is_default=False)
        address.is_default = True
    address.save()
    return address


@transaction.atomic
def delete_address(owner, pk):
    User.objects.select_for_update().get(pk=owner.pk)
    address = get_object_or_404(owner.addresses, pk=pk)
    was_default = address.is_default
    address.delete()
    if was_default:
        replacement = owner.addresses.order_by("pk").first()
        if replacement:
            replacement.is_default = True
            replacement.save(update_fields=["is_default"])
