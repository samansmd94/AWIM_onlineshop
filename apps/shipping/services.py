from django.db import connection
from django.utils.translation import gettext

from .models import City, CityRate, ProvinceRate


class ShippingError(ValueError):
    pass


def lock_configuration():
    # SHARE locks are compatible across checkouts, but conflict with DML.
    with connection.cursor() as cursor:
        cursor.execute(
            "LOCK TABLE shipping_province, shipping_city, "
            "shipping_provincerate, shipping_cityrate IN SHARE MODE"
        )


def quote(city_id, subtotal):
    city = (
        City.objects.select_related("province")
        .filter(pk=city_id, is_active=True, province__is_active=True)
        .first()
    )
    if not city:
        raise ShippingError(gettext("The shipping destination is invalid."))
    rate = CityRate.objects.filter(city=city).first()
    if rate is None:
        rate = ProvinceRate.objects.filter(province=city.province).first()
    if rate is None or not rate.enabled:
        raise ShippingError(gettext("Shipping to this destination is currently unavailable."))
    return {
        "fee": 0
        if rate.free_threshold is not None and subtotal >= rate.free_threshold
        else rate.fee,
        "estimate": rate.estimate,
        "rate_type": rate._meta.model_name,
        "rate_id": rate.pk,
        "configured_fee": rate.fee,
        "free_threshold": rate.free_threshold,
    }
