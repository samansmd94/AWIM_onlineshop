from django.contrib import admin
from django.db.models import Exists, OuterRef, Q
from django.utils.translation import gettext_lazy as _

from .models import ProductImage, Specification


class BilingualFields:
    def formfield_for_dbfield(self, db_field, request, **kwargs):
        field = super().formfield_for_dbfield(db_field, request, **kwargs)
        if field and db_field.name.endswith("_en"):
            field.widget.attrs.update(dir="ltr", lang="en")
        elif field and db_field.name in {
            "title",
            "description",
            "name",
            "summary",
            "caption",
            "alt",
            "seo_title",
            "seo_description",
        }:
            field.widget.attrs.update(dir="rtl", lang="fa")
        return field


def missing_english():
    gaps = Q(title_en="") | Q(primary_category__name_en="")
    for key in ("description", "summary", "seo_title", "seo_description"):
        gaps |= ~Q(**{key: ""}) & Q(**{key + "_en": ""})
    return (
        gaps
        | Q(Exists(ProductImage.objects.filter(product_id=OuterRef("pk"), alt_en="")))
        | Q(
            Exists(
                Specification.objects.filter(product_id=OuterRef("pk")).filter(
                    Q(value__name_en="") | Q(value__attribute__name_en="")
                )
            )
        )
    )


class TranslationFilter(admin.SimpleListFilter):
    title = _("English catalog content")
    parameter_name = "english"

    def lookups(self, request, model_admin):
        return (("missing", _("Translation needed")), ("ready", _("Translated")))

    def queryset(self, request, queryset):
        if self.value() in {"missing", "ready"}:
            return queryset.filter(translation_missing=self.value() == "missing")
        return queryset
