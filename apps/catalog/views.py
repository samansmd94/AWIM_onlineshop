from django.conf import settings
from django.db.models import Exists, OuterRef, Prefetch, Q
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe
from django.views.decorators.vary import vary_on_headers

from apps.catalog.services import available_quantity

from .context import visible_categories
from .demo_photos import demo_preview
from .department_stories import department_story
from .departments import (
    DEPARTMENT_KEYS_BY_SLUG,
    DEPARTMENTS,
    DISCOVERY_DEPARTMENTS,
    LEGACY_DEPARTMENT_KEYS,
    LEGACY_JEWELRY_URLS,
    obsolete_jewelry_category,
)
from .models import AttributeValue, Category, Specification, Variant, normalized
from .queries import public_products
from .services import display_image, effective_price
from .templatetags.storefront import toman


def prepared(query, *, variants=None, at=None):
    from apps.orders.services import with_reserved
    from apps.reviews.services import with_ratings

    return with_ratings(query).prefetch_related(
        "images",
        "discounts__variants",
        *(("specification_set",) if variants is None else ()),
        Prefetch(
            "variants",
            queryset=(
                with_reserved(Variant.objects.filter(active=True), at=at)
                if variants is None
                else variants
            ).prefetch_related("values__attribute"),
        ),
    )


def card(product, at, variants=None):
    variants = list(product.variants.all()) if variants is None else variants
    prices = [effective_price(v, at=at, discounts=product.discounts.all()) for v in variants]
    return {
        "product": product,
        "image": display_image(product),
        "price": min(prices, key=lambda p: p.effective, default=None),
        "max_price": max((p.effective for p in prices), default=None),
        "variant": variants[0] if product.kind == "simple" and len(variants) == 1 else None,
        "available": not product.development_preview
        and product.selling_enabled
        and any(available_quantity(v) > 0 for v in variants),
    }


def categories():
    return visible_categories()


@require_safe
def home(request):
    stories = [department_story(item) for item in DEPARTMENTS]
    return render(request, "home.html", {"departments": DISCOVERY_DEPARTMENTS, "stories": stories})


@require_safe
def department_landing(request, key):
    department = next((item for item in DEPARTMENTS if item.key == key), None)
    if department is None:
        raise Http404
    return listing(request, department=department)


def bounded_number(raw):
    return int(raw) if raw and raw.isascii() and raw.isdecimal() and len(raw) <= 18 else None


@require_safe
@vary_on_headers("HX-Request")
def listing(request, slug=None, offers=False, department=None):
    selected_department = request.GET.get("department", "")
    catalog_department = department or (
        next((item for item in DEPARTMENTS if item.key == selected_department), None)
        if not slug and not request.GET.get("category")
        else None
    )
    visible = categories() if catalog_department else []
    category_slug = slug or (request.GET.get("category", "")[:80] if not department else "")
    category = Category.objects.filter(slug=category_slug).first() if category_slug else None
    key = DEPARTMENT_KEYS_BY_SLUG.get(category_slug) or LEGACY_DEPARTMENT_KEYS.get(category_slug)
    if key and (category_slug.startswith("awim-") or category is None):
        return redirect("catalog:department", key=key, permanent=True)
    if (
        category
        and (category_slug in LEGACY_JEWELRY_URLS or not category.active)
        and obsolete_jewelry_category(category)
    ):
        return redirect("catalog:department", key="jewelry", permanent=True)
    if category_slug and (category is None or not category.hierarchy_active()):
        raise Http404
    query = normalized(request.GET.get("q", "")[:120])[:120]
    available = request.GET.get("available") == "1"
    at = timezone.now()
    discounted = offers or request.GET.get("discount") == "1"
    from .listing import matching_variants, page_products

    products = public_products(category=category, descendants=True, search=query, at=at)
    if catalog_department:
        roots = catalog_department.roots(visible)
        branch = {root.pk for root in roots}
        while True:
            descendants = {row.pk for row in visible if row.parent_id in branch}
            if descendants <= branch:
                break
            branch.update(descendants)
        products = products.filter(primary_category_id__in=branch)

    low = bounded_number(request.GET.get("min"))
    high = bounded_number(request.GET.get("max"))
    selected = request.GET.getlist("value")[:20]
    selected_ids = {n for raw in selected if (n := bounded_number(raw)) is not None}
    variants = matching_variants(
        at=at,
        selected_ids=selected_ids,
        available=available,
        discounted=discounted,
        low=low,
        high=high,
    )
    sort = request.GET.get("sort", "")
    rating = bounded_number(request.GET.get("rating"))
    preview = None
    if not available and not discounted and low is None and high is None:
        preview = Q()
        for value_id in selected_ids:
            preview &= Q(
                Exists(Specification.objects.filter(product_id=OuterRef("pk"), value_id=value_id))
            )
    page = page_products(
        products,
        variants,
        sort,
        request.GET.get("page"),
        rating=rating if rating in range(1, 6) else None,
        preview=preview,
    )
    # The page slice is already bounded before fetching image and variant details.
    page.object_list = [
        card(product, at) for product in prepared(page.object_list, variants=variants, at=at)
    ]
    params = request.GET.copy()
    params.pop("page", None)
    return render(
        request,
        "catalog/results.html"
        if request.headers.get("HX-Request") == "true"
        else "catalog/list.html",
        {
            "page": page,
            "category": category,
            "department": department,
            "story": department_story(department) if department else None,
            "departments": DEPARTMENTS,
            "selected_department": selected_department,
            "q": query,
            "offers": offers,
            "discounted": discounted,
            "category_slug": slug,
            "params": params.urlencode(),
            "sort": sort,
            "rating": rating,
            "rating_options": range(1, 6),
            "available": available,
            "low": low,
            "high": high,
            "values": AttributeValue.objects.select_related("attribute"),
            "selected_ids": selected_ids,
            "heading": department.name
            if department
            else category.name
            if category
            else ("پیشنهادهای ویژه" if offers else "جستجوی محصولات" if query else "همه محصولات"),
        },
    )


@require_safe
def suggestions(request):
    query = normalized(request.GET.get("q", "")[:120])[:120]
    results = []
    if len(query) >= 2:
        results = [
            {"title": p.title, "url": reverse("catalog:detail", args=[p.slug])}
            for p in public_products(search=query)[:6]
        ]
    return JsonResponse({"results": results})


def variant_options(product, at):
    variants = []
    active = list(product.variants.all())
    for variant in active:
        price = effective_price(variant, at=at, discounts=product.discounts.all())
        image = display_image(product, variant)
        variants.append(
            {
                "id": variant.pk,
                "sku": variant.sku,
                "label": "، ".join(str(v) for v in variant.values.all()) or "مدل اصلی",
                "price": price.effective,
                "original": price.original,
                "price_text": toman(price.effective),
                "original_text": toman(price.original),
                "stock": min(
                    available_quantity(variant), getattr(settings, "CART_MAX_QUANTITY", 99)
                )
                if product.selling_enabled
                else 0,
                "image": image.file.url if image else "",
                "preview": demo_preview(product, image) if image and not image.variant_id else "",
            }
        )
    return variants


@never_cache
@require_safe
def variant_selection(request, slug):
    product = get_object_or_404(prepared(public_products()), slug=slug)
    selected = next(
        (
            v
            for v in variant_options(product, timezone.now())
            if str(v["id"]) == request.GET.get("variant")
        ),
        None,
    )
    if selected is None:
        return JsonResponse({"error": "مدل انتخاب‌شده در دسترس نیست."}, status=400)
    return JsonResponse(selected)


@require_safe
@vary_on_headers("HX-Request", "HX-Target")
def detail(request, slug):
    if (
        request.headers.get("HX-Request") == "true"
        and request.headers.get("HX-Target") == "review-results"
    ):
        from apps.reviews.views import public_context

        product = get_object_or_404(public_products(), slug=slug)
        return render(request, "reviews/results.html", public_context(request, product))
    product = get_object_or_404(prepared(public_products()), slug=slug)
    at = timezone.now()
    active = list(product.variants.all())
    variants = variant_options(product, at)
    requested = request.GET.get("variant")
    selected = next((v for v in variants if str(v["id"]) == requested), None)
    if requested is not None and selected is None:
        raise Http404
    if selected is None and len(variants) == 1:
        selected = variants[0]
    quantity = bounded_number(request.GET.get("quantity"))
    if "quantity" in request.GET and (
        selected is None or quantity is None or not 1 <= quantity <= selected["stock"]
    ):
        return render(request, "400.html", status=400)
    related = prepared(public_products(category=product.primary_category).exclude(pk=product.pk))[
        :4
    ]
    cover = display_image(
        product, next((v for v in active if selected and v.pk == selected["id"]), None)
    )
    cover_preview = demo_preview(product, cover) if cover and not cover.variant_id else ""
    gallery_preview = cover_preview or next((v["preview"] for v in variants if v["preview"]), "")
    from apps.reviews.views import public_context

    return render(
        request,
        "catalog/detail.html",
        {
            "product": product,
            "categories": categories(),
            "variants": variants,
            "selected": selected,
            "quantity": quantity or 1,
            "gallery": [
                i
                for i in product.images.all()
                if not i.variant_id or i.variant_id in {v.pk for v in active}
            ],
            "cover": cover,
            "preview": cover_preview,
            "gallery_preview": gallery_preview,
            "specifications": Specification.objects.filter(product=product).select_related(
                "value__attribute"
            ),
            "related": [card(p, at) for p in related],
            **public_context(request, product),
        },
    )


PAGES = {
    "about": (
        "درباره ما",
        "آویم، دنیایی در حرکت. مجموعه فعلی فروشگاه شامل زیورآلات و اکسسوری است.",
    ),
    "contact": ("تماس با ما", "اطلاعات تماس رسمی پس از تأیید مالک فروشگاه منتشر می‌شود."),
    "faq": ("پرسش‌های متداول", "برای مشاهده قیمت و موجودی، صفحه هر محصول را بررسی کنید."),
    "shipping": ("ارسال سفارش", "جزئیات ارسال پس از تأیید ضوابط فروشگاه اعلام خواهد شد."),
    "returns": ("بازگشت کالا", "شرایط بازگشت کالا در دست بررسی و تأیید است."),
    "privacy": ("حریم خصوصی", "متن نهایی سیاست حریم خصوصی پیش از آغاز فروش تأیید خواهد شد."),
    "terms": ("شرایط استفاده", "شرایط نهایی خرید و استفاده پیش از آغاز فروش تأیید خواهد شد."),
}


@require_safe
def information(request, slug):
    if slug not in PAGES:
        raise Http404
    title, body = PAGES[slug]
    return render(
        request, "catalog/info.html", {"heading": title, "body": body, "categories": categories()}
    )
