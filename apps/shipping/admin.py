from django.contrib import admin
from django.utils.translation import gettext_lazy

from .models import City, CityRate, Province, ProvinceRate


@admin.register(Province)
class ProvinceAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name",)


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ("name", "province", "is_active")
    list_filter = ("province", "is_active")
    search_fields = ("name", "province__name")


class RateAdmin(admin.ModelAdmin):
    list_filter = ("enabled",)

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == "free_threshold":
            kwargs["help_text"] = gettext_lazy(
                "Leave blank to disable free shipping by subtotal. The threshold is based on the "
                "discounted items subtotal in Toman, before shipping. Zero makes shipping free."
            )
        return super().formfield_for_dbfield(db_field, request, **kwargs)


@admin.register(ProvinceRate)
class ProvinceRateAdmin(RateAdmin):
    list_display = ("province", "enabled", "fee", "free_threshold")
    list_select_related = ("province",)
    search_fields = ("province__name",)


@admin.register(CityRate)
class CityRateAdmin(RateAdmin):
    list_display = ("city_name", "enabled", "fee", "free_threshold")
    list_select_related = ("city__province",)
    search_fields = ("city__name", "city__province__name")

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == "enabled":
            kwargs["help_text"] = gettext_lazy(
                "A city rate overrides the province rate. Disable it to block shipping to this "
                "city. Delete the override to use the province rate again."
            )
        return super().formfield_for_dbfield(db_field, request, **kwargs)

    @admin.display(description=gettext_lazy("City"), ordering="city__name")
    def city_name(self, obj):
        return str(obj)
