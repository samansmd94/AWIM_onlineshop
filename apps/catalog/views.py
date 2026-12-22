from django.conf import settings
from django.db.models import Case, Exists, OuterRef, Prefetch, Q, Subquery, Value, When
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext, gettext_lazy
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe
from django.views.decorators.vary import vary_on_headers

from apps.catalog.services import available_quantity

from .context import visible_categories
from .demo_photos import demo_preview
from .department_stories import department_story
from .departments import (
    DEPARTMENT_KEYS_BY_SLUG,
    LEGACY_DEPARTMENT_KEYS,
    LEGACY_JEWELRY_URLS,
    obsolete_jewelry_category,
    presentations,
)
from .models import AttributeValue, Category, Product, Specification, Variant, normalized
from .queries import public_products
from .services import display_image, effective_price
from .templatetags.storefront import toman


def prepared(query, *, variants=None, at=None):
    from apps.orders.services import with_reserved
    from apps.reviews.services import with_ratings

    brand = Specification.objects.filter(
        product_id=OuterRef("pk"), value__attribute__name__in=("برند", "برند یا تأمین‌کننده")
    ).order_by("pk")
    return (
        with_ratings(query)
        .annotate(card_brand=Subquery(brand.values("value__name")[:1]))
        .prefetch_related(
            "images",
            "discounts__variants",
            *(
                (
                    Prefetch(
                        "specification_set",
                        queryset=Specification.objects.select_related("value__attribute"),
                    ),
                )
                if variants is None
                else ()
            ),
            Prefetch(
                "variants",
                queryset=(
                    with_reserved(Variant.objects.filter(active=True), at=at).prefetch_related(
                        "values__attribute"
                    )
                    if variants is None
                    else variants
                ),
            ),
        )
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
    stories = [department_story(item) for item in presentations(request, "home")]
    return render(
        request,
        "home.html",
        {"departments": presentations(request, "discovery"), "stories": stories},
    )


@require_safe
def department_landing(request, key):
    department = next((item for item in presentations(request) if item.key == key), None)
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
        next((item for item in presentations(request) if item.key == selected_department), None)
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

    facet_products = products.order_by().values("pk")
    values = AttributeValue.objects.select_related("attribute").filter(
        Q(
            Exists(
                Specification.objects.filter(product_id__in=facet_products, value_id=OuterRef("pk"))
            )
        )
        | Q(
            Exists(
                Variant.objects.filter(
                    product_id__in=facet_products, active=True, values=OuterRef("pk")
                )
            )
        )
    )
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
    active_filters = []
    for value in values.filter(pk__in=selected_ids).iterator() if selected_ids else ():
        remaining = params.copy()
        remaining.setlist("value", [str(pk) for pk in sorted(selected_ids - {value.pk})])
        active_filters.append((value.display_label, request.path + "?" + remaining.urlencode()))
    for name, label in (
        ("min", gettext("Lowest price")),
        ("max", gettext("Highest price")),
        ("available", gettext("Available for purchase")),
        ("discount", gettext("Special offer")),
        ("rating", gettext("Minimum rating")),
    ):
        if params.get(name):
            remaining = params.copy()
            remaining.pop(name)
            active_filters.append((label, request.path + "?" + remaining.urlencode()))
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
            "departments": presentations(request),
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
            "values": values,
            "selected_ids": selected_ids,
            "active_filters": active_filters,
            "heading": department.name
            if department
            else category.display_name
            if category
            else (
                gettext("Special offers")
                if offers
                else gettext("Search products")
                if query
                else gettext("All products")
            ),
        },
    )


@require_safe
def suggestions(request):
    query = normalized(request.GET.get("q", "")[:120])[:120]
    results = []
    if len(query) >= 2:
        at = timezone.now()
        for product in prepared(public_products(search=query)[:6], at=at):
            item = card(product, at)
            image = item["image"]
            results.append(
                {
                    "title": product.display_title,
                    "url": reverse("catalog:detail", args=[product.slug]),
                    "department": product.primary_category.display_name,
                    "image": image.file.url if image else "",
                    "price": toman(item["price"].effective)
                    if item["available"] and item["price"]
                    else "",
                    "available": item["available"],
                }
            )
    return JsonResponse({"results": results})


@require_safe
@vary_on_headers("HX-Request")
def quick_view(request, slug):
    at = timezone.now()
    product = get_object_or_404(prepared(public_products(), at=at), slug=slug)
    variants = variant_options(product, at)
    requested = request.GET.get("variant")
    selected = next((v for v in variants if str(v["id"]) == requested), None)
    if requested is None and len(variants) == 1:
        selected = variants[0]
    template = (
        "catalog/quick_panel.html"
        if request.headers.get("HX-Request") == "true"
        else "catalog/quick.html"
    )
    return render(
        request,
        template,
        {
            "variants": variants,
            "selected": selected,
            "invalid_variant": requested is not None and selected is None,
            "item": card(product, at),
            "specifications": Specification.objects.filter(product=product)
            .select_related("value__attribute")
            .order_by("pk")[:6],
        },
    )


@require_safe
def recent_products(request):
    slugs = list(dict.fromkeys(request.GET.getlist("product")[:8]))
    products = public_products().filter(slug__in=slugs)
    visible = {
        product.slug: {
            "title": product.display_title,
            "url": reverse("catalog:detail", args=[product.slug]),
        }
        for product in products
    }
    return JsonResponse({"results": [visible[slug] for slug in slugs if slug in visible]})


@require_safe
def compare(request):
    selected = list(dict.fromkeys(request.GET.getlist("product")[:5]))
    error = ""
    items, specifications = [], []
    if len(selected) > 4:
        error = gettext("You can compare up to four products.")
    elif selected:
        at = timezone.now()
        products = prepared(public_products().filter(slug__in=selected), at=at)
        by_slug = {product.slug: product for product in products}
        if len(by_slug) != len(selected):
            error = gettext("One of the selected products is unavailable.")
        elif len({product.primary_category_id for product in by_slug.values()}) != 1:
            error = gettext("Compared products must belong to the same category.")
        else:
            positions = {by_slug[slug].pk: index for index, slug in enumerate(selected)}
            fields = {}
            rows = (
                Specification.objects.filter(product_id__in=positions)
                .select_related("value__attribute")
                .order_by("value__attribute__name", "pk")
            )
            for spec in rows:
                attribute = spec.value.attribute
                cells = fields.setdefault(attribute.pk, (attribute, [[] for _ in selected]))[1]
                cells[positions[spec.product_id]].append(spec.value.display_name)
            identity_labels = {"مدل", "برند", "برند یا تأمین‌کننده"}
            shared = any(
                all(cells) and label.name not in identity_labels for label, cells in fields.values()
            )
            if len(selected) > 1 and not shared:
                error = gettext("Products must have a shared recorded attribute to be compared.")
            else:
                items = [card(by_slug[slug], at) for slug in selected]
                for item in items:
                    remaining = [slug for slug in selected if slug != item["product"].slug]
                    item["remove_url"] = reverse("catalog:compare", query={"product": remaining})
                specifications = [
                    (attribute.display_name, cells) for attribute, cells in fields.values()
                ]
    return render(
        request,
        "catalog/compare.html",
        {
            "items": items,
            "specifications": specifications,
            "error": error,
        },
        status=400 if error else 200,
    )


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
                "label": "، ".join(v.display_label for v in variant.values.all())
                or gettext("Default variant"),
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
        return JsonResponse({"error": gettext("The selected variant is unavailable.")}, status=400)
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
    product = prepared(public_products()).filter(slug=slug).first()
    if not product:
        from apps.store.models import FormerSlug

        alias = FormerSlug.objects.filter(slug=slug).first()
        if alias and not Product.objects.filter(slug=slug).exists():
            target = get_object_or_404(
                public_products(), pk=alias.product_id, created_at=alias.original_created_at
            )
            return redirect("catalog:detail", slug=target.slug)
        raise Http404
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
    common = Specification.objects.filter(
        product_id=OuterRef("pk"),
        value_id__in=Specification.objects.filter(product=product).values("value_id"),
    )
    related = prepared(
        public_products(category=product.primary_category)
        .exclude(pk=product.pk)
        .alias(related_rank=Case(When(Exists(common), then=Value(0)), default=Value(1)))
        .order_by("related_rank", "-published_at", "pk"),
        at=at,
    )[:4]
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
            "specifications": product.specification_set.all(),
            "related": [card(p, at) for p in related],
            **public_context(request, product),
        },
    )


PAGES = {
    "about": (
        gettext_lazy("About us"),
        gettext_lazy(
            "AWIM, a world in motion. The current store collection includes "
            "jewelry and accessories."
        ),
    ),
    "contact": (
        gettext_lazy("Contact us"),
        gettext_lazy("Official contact information will be published after store owner approval."),
    ),
    "faq": (
        gettext_lazy("Frequently asked questions"),
        gettext_lazy("Check each product page for price and availability."),
    ),
    "shipping": (
        gettext_lazy("Order shipping"),
        gettext_lazy("Shipping details will be announced after store policies are approved."),
    ),
    "returns": (
        gettext_lazy("Product returns"),
        gettext_lazy("Product return terms are under review and approval."),
    ),
    "privacy": (
        gettext_lazy("Privacy"),
        gettext_lazy("The final privacy policy will be approved before sales begin."),
    ),
    "terms": (
        gettext_lazy("Terms of use"),
        gettext_lazy("Final purchase and usage terms will be approved before sales begin."),
    ),
}


@require_safe
def information(request, slug):
    if slug not in PAGES:
        raise Http404
    from apps.store.models import PolicyRevision

    from .models import localized_content

    title, body = PAGES[slug]
    revision = PolicyRevision.objects.filter(page=slug, published=True).first()
    if revision:
        body = localized_content(revision, "body")
    return render(
        request,
        "catalog/info.html",
        {"heading": title, "body": body, "revision": revision, "page": slug},
    )
