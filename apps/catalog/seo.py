import json
from xml.etree.ElementTree import Element, SubElement, tostring

from django.conf import settings
from django.http import HttpResponse
from django.urls import reverse
from django.utils.encoding import iri_to_uri
from django.utils.html import strip_tags
from django.utils.safestring import mark_safe
from django.utils.translation import gettext
from django.views.decorators.http import require_safe

from .context import visible_categories
from .departments import LEGACY_DEPARTMENT_KEYS, category_url
from .models import Product
from .queries import public_products

PUBLIC_NAMES = {
    "home",
    "catalog:products",
    "catalog:category",
    "catalog:department",
    "catalog:detail",
    "catalog:offers",
    "catalog:info",
}


def indexable(request):
    return bool(
        settings.PUBLIC_INDEXING_ENABLED
        and settings.PUBLIC_SITE_ORIGIN
        and request.resolver_match
        and request.resolver_match.view_name in PUBLIC_NAMES
        and not request.GET
        and request.headers.get("HX-Request") != "true"
    )


def absolute(path):
    return settings.PUBLIC_SITE_ORIGIN + iri_to_uri(path) if settings.PUBLIC_SITE_ORIGIN else ""


def metadata(context):
    request = context.get("request")
    if not request:
        return {}
    name = request.resolver_match.view_name if request.resolver_match else ""
    product = context.get("product") if name == "catalog:detail" else None
    title = (
        (product.display_seo_title or product.display_title)
        if product
        else context.get("heading", gettext("AWIM | A world in motion"))
    )
    store = context.get("store")
    brand = str(store.display_name) if store else "آویم"
    category = context.get("category")
    if category and category.display_seo_title:
        title = category.display_seo_title
    description = (
        strip_tags(
            product.display_seo_description or product.display_summary or product.display_title
        )
        if product
        else (
            category.display_seo_description
            or category.display_description
            or gettext("View the %(category)s collection at AWIM")
            % {"category": category.display_name}
        )
        if category
        else strip_tags(
            str(
                context.get("body")
                or (store and name == "home" and store.display_description)
                or gettext("%(title)s; AWIM jewelry and accessories collection.") % {"title": title}
            )
        )
    )
    canonical = absolute(request.path) if name in PUBLIC_NAMES else ""
    data = []
    can_index = indexable(request) and not (product and product.development_preview)
    if canonical and can_index:
        origin = settings.PUBLIC_SITE_ORIGIN
        data.extend(
            [
                {
                    "@context": "https://schema.org",
                    "@type": "OnlineStore",
                    "name": brand,
                    "url": origin,
                },
                {
                    "@context": "https://schema.org",
                    "@type": "WebSite",
                    "name": brand,
                    "url": origin,
                },
            ]
        )
        if product:
            node = {
                "@context": "https://schema.org",
                "@type": "Product",
                "name": product.display_title,
                "description": description,
                "url": canonical,
            }
            cover = context.get("cover")
            if cover and cover.file:
                node["image"] = absolute(cover.file.url)
            offers = [
                {
                    "@type": "Offer",
                    "price": v["price"] * 10,
                    "priceCurrency": "IRR",
                    "availability": "https://schema.org/"
                    + (
                        "InStock"
                        if v["stock"]
                        and product.selling_enabled
                        and not (store and store.suspended)
                        else "OutOfStock"
                    ),
                    "sku": v["sku"],
                }
                for v in context.get("variants", [])
            ]
            if offers:
                node["offers"] = offers[0] if len(offers) == 1 else offers
            stats = context.get("review_stats", {})
            if stats.get("count"):
                node["aggregateRating"] = {
                    "@type": "AggregateRating",
                    "ratingValue": float(stats["average"]),
                    "ratingCount": stats["count"],
                }
            data.append(node)
            data.append(
                {
                    "@context": "https://schema.org",
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {
                            "@type": "ListItem",
                            "position": 1,
                            "name": gettext("Home"),
                            "item": origin + "/",
                        },
                        {
                            "@type": "ListItem",
                            "position": 2,
                            "name": product.primary_category.display_name,
                            "item": absolute(category_url(product.primary_category)),
                        },
                        {
                            "@type": "ListItem",
                            "position": 3,
                            "name": product.display_title,
                            "item": canonical,
                        },
                    ],
                }
            )
    cover = context.get("cover") if product else None
    image = absolute(cover.file.url) if cover and cover.file else ""
    encoded = (
        json.dumps(data, ensure_ascii=False)
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
    )
    return {
        "title": title,
        "description": description[:160],
        "canonical": canonical,
        "indexable": can_index,
        "image": image,
        "structured": mark_safe(encoded) if data else "",
    }


@require_safe
def robots(request):
    lines = ["User-agent: *", "Allow: /"]
    if settings.PUBLIC_INDEXING_ENABLED and settings.PUBLIC_SITE_ORIGIN:
        lines.append("Sitemap: " + absolute(reverse("sitemap")))
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")


@require_safe
def sitemap(request):
    root = Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    if settings.PUBLIC_INDEXING_ENABLED and settings.PUBLIC_SITE_ORIGIN:
        paths = [reverse("home"), reverse("catalog:products"), reverse("catalog:offers")]
        paths.extend(
            category_url(category)
            for category in visible_categories()
            if not (category.slug.startswith("awim-") and category.slug in LEGACY_DEPARTMENT_KEYS)
        )
        paths.extend(
            reverse("catalog:info", args=[slug])
            for slug in ("about", "contact", "faq", "shipping", "returns", "privacy", "terms")
        )
        paths.extend(
            reverse("catalog:detail", args=[slug])
            for slug in public_products()
            .exclude(demo_key__startswith=Product.PREVIEW_KEY_PREFIX)
            .values_list("slug", flat=True)
        )
        for path in paths:
            SubElement(SubElement(root, "url"), "loc").text = absolute(path)
    return HttpResponse(
        tostring(root, encoding="utf-8", xml_declaration=True), content_type="application/xml"
    )
