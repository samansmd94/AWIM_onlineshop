"""Read-only, provider-independent inspection of saved offers."""

from dataclasses import dataclass
from functools import lru_cache
from urllib.parse import urlsplit

from django.db.models import Exists, OuterRef, Prefetch
from django.urls import reverse
from django.utils import timezone
from django.utils.html import strip_tags
from PIL import Image

from apps.orders.services import available, with_reserved
from apps.store.models import StoreSettings

from .models import Category, Product, Specification, Variant
from .queries import public_products
from .services import display_image, effective_price


@dataclass(frozen=True)
class Offer:
    product: int
    variant: int
    sku: str
    title: str
    description: str
    category: str
    department: str
    regular: int
    effective: int
    quantity: int
    images: tuple
    attributes: dict
    canonical: str
    url: str
    created: str
    status: str
    selling: bool
    currency: str = "IRT"


@dataclass(frozen=True)
class Inspection:
    product: int
    variant: int | None
    reasons: tuple
    offer: Offer | None = None
    warning: bool = False


def inspect_catalog(query=None, *, origin="https://catalog.test"):
    # Synthetic origin only. Hosted origin approval belongs to 8B.
    if origin != "https://catalog.test":
        raise ValueError("Unapproved verification origin")
    at = timezone.now()
    suspended = StoreSettings.objects.filter(suspended=True).exists()
    categories = dict(Category.objects.values_list("pk", "parent_id"))
    names = dict(Category.objects.values_list("pk", "name"))

    @lru_cache(maxsize=256)
    def image_info(name):
        from django.core.files.storage import default_storage

        if not name or not name.startswith("catalog/") or ".." in name or "\\" in name:
            return None
        try:
            url = default_storage.url(name)
            parts = urlsplit(url)
            if (
                parts.scheme
                or parts.netloc
                or parts.query
                or parts.fragment
                or not url.startswith("/media/catalog/")
                or len(origin + url) > 1000
            ):
                return None
            with default_storage.open(name, "rb") as stream, Image.open(stream) as image:
                size = min(image.size)
                if image.format not in {"JPEG", "PNG", "WEBP"} or size < 600:
                    return None
                image.verify()
            return origin + url, size < 900
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
            return None

    products = Product.objects.all() if query is None else query
    products = products.annotate(
        visible=Exists(public_products().filter(pk=OuterRef("pk")))
    ).prefetch_related(
        "images",
        "discounts__variants",
        Prefetch(
            "specification_set",
            queryset=Specification.objects.select_related("value__attribute").order_by("pk"),
        ),
        Prefetch(
            "variants",
            queryset=with_reserved(Variant.objects.filter(active=True), at=at)
            .order_by("pk")
            .prefetch_related("values__attribute"),
        ),
    )
    for p in products.iterator(chunk_size=100):
        errors = []
        if p.status != "published":
            errors.append("status")
        if p.demo_key:
            errors.append("demo")
        if not p.selling_enabled:
            errors.append("selling")
        if suspended:
            errors.append("suspended")
        if not p.visible:
            errors.append("hidden")
        if not p.title.strip() or len(p.title) > 500:
            errors.append("title")
        if not p.slug:
            errors.append("url")
        if not any(i.cover and i.file for i in p.images.all()):
            errors.append("image")
        root = p.primary_category_id
        seen = set()
        while root in categories and categories[root] and root not in seen:
            seen.add(root)
            root = categories[root]
        if root not in names or root in seen or not names.get(p.primary_category_id, "").strip():
            errors.append("category")
        variants = list(p.variants.all())
        if not variants:
            errors.append("variant")
        if errors:
            yield Inspection(p.pk, None, tuple(errors))
            continue
        canonical = origin + reverse("catalog:detail", args=[p.slug])
        for v in variants:
            errors = []
            if not v.sku.strip():
                errors.append("sku")
            price = effective_price(v, at=at, discounts=p.discounts.all())
            if not 0 < price.effective <= price.original:
                errors.append("price")
            url = canonical + (f"?variant={v.pk}" if p.kind == "variable" else "")
            if len(url) > 1500:
                errors.append("url")
            main = display_image(p, v)
            links = []
            warning = False
            for item in [main] + [
                i for i in p.images.all() if i != main and i.variant_id in (None, v.pk)
            ]:
                info = image_info(item.file.name) if item else None
                if not info:
                    if item == main:
                        errors.append("image")
                    continue
                links.append(info[0])
                warning |= info[1]
            specs = {}
            values = list(v.values.all())
            if p.kind == "variable" and not values:
                errors.append("variant")
            for value in [row.value for row in p.specification_set.all()] + sorted(
                values, key=lambda x: x.pk
            ):
                key = value.attribute.name.strip()
                if not key or not value.name.strip():
                    errors.append("variant")
                specs.setdefault(key, []).append(value.name)
            if errors:
                yield Inspection(p.pk, v.pk, tuple(dict.fromkeys(errors)))
                continue
            yield Inspection(
                p.pk,
                v.pk,
                (),
                Offer(
                    p.pk,
                    v.pk,
                    v.sku,
                    p.title.strip(),
                    strip_tags(p.description).strip(),
                    names[p.primary_category_id],
                    names[root],
                    price.original,
                    price.effective,
                    available(v),
                    tuple(dict.fromkeys(links)),
                    {key: "، ".join(vals) for key, vals in specs.items()},
                    canonical,
                    url,
                    p.created_at.isoformat(),
                    p.status,
                    p.selling_enabled,
                ),
                warning,
            )
