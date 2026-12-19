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

    @admin.display(description=gettext_lazy("City"), ordering="city__name")
    def city_name(self, obj):
        return str(obj)
