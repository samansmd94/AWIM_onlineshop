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


@register.simple_tag(takes_context=True)
def navigation_departments(context):
    if not getattr(context, "request", None):
        return ()
    from apps.catalog.departments import presentations

    return presentations(context.request, "navigation")


@register.simple_tag(takes_context=True)
def page_seo(context):
    from apps.catalog.seo import metadata

    return metadata(context)


@register.filter
def sized_image(image, width):
    from apps.catalog.renditions import rendition

    return rendition(image.file, width) or image.file.url


@register.filter
def card_sources(image):
    from apps.catalog.renditions import rendition

    return ", ".join(f"{url} {w}w" for w in (400, 800) if (url := rendition(image.file, w)))


@register.simple_tag(takes_context=True)
def storefront_settings(context):
    from apps.store.models import StoreSettings

    request = getattr(context, "request", None)
    if not request or not request.resolver_match or context.get("private_preview"):
        return None
    return StoreSettings.objects.first()
