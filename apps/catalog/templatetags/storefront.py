from django import template
from django.utils.translation import get_language

register = template.Library()


@register.filter
def fa_number(value):
    if get_language() == "en":
        return str(value).translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٬", "01234567890123456789,"))
    return str(value).translate(str.maketrans("0123456789,", "۰۱۲۳۴۵۶۷۸۹٬"))


@register.filter
def toman(value):
    return fa_number(f"{value:,}") if isinstance(value, int) else "—"


@register.filter
def category_photo(slug):
    names = {"necklaces", "earrings", "rings", "bracelets", "anklets", "sets", "accessories"}
    return f"storefront/photos/{slug if slug in names else 'editorial'}.webp"


@register.filter
def category_link(category):
    from apps.catalog.departments import category_url

    return category_url(category)


@register.simple_tag
def product_preview(product, image):
    from apps.catalog.demo_photos import demo_preview

    return demo_preview(product, image)


@register.simple_tag
def navigation_departments():
    from apps.catalog.departments import DEPARTMENTS

    return DEPARTMENTS


@register.simple_tag(takes_context=True)
def page_seo(context):
    from apps.catalog.seo import metadata

    return metadata(context)
