from django.db import connection
from django.utils.translation import gettext as _

from apps.cart.services import ShoppingError

from .models import StoreSettings


def ensure_open():
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock_shared(503105)")
    if StoreSettings.objects.filter(suspended=True).exists():
        raise ShoppingError(_("New purchases are temporarily suspended."))
