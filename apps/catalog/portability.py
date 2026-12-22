"""Bounded, signed CSV plans. Each row describes a sellable item."""

import csv
import hashlib
from io import StringIO

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.translation import gettext as _

from apps.orders.services import reserved

from .models import AttributeValue, Category, Product, Specification, Variant
from .services import adjust_stock, assign_parent_sku, save_variant, sku_code

TEXT = (
    "title",
    "title_en",
    "description",
    "description_en",
    "summary",
    "summary_en",
    "seo_title",
    "seo_title_en",
    "seo_description",
    "seo_description_en",
)
FIELDS = (
    "product_id",
    "variant_id",
    "parent_sku",
    "sku",
    "slug",
    "kind",
    "category",
    *TEXT,
    "specifications",
    "options",
    "price",
    "stock",
    "images",
)


def safe(value):
    text = str(value)
    return (
        "'" + text
        if text.lstrip().startswith(("=", "+", "-", "@", "'"))
        or text.startswith(("\t", "\r", "\n"))
        else text
    )


def ids(values):
    return "|".join(map(str, sorted(values)))


def export(products):
    output = StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(FIELDS)
    for p in products:
        specs = ids(p.specification_set.values_list("value_id", flat=True))
        images = ids(p.images.values_list("pk", flat=True))
        for v in p.variants.all():
            writer.writerow(
                map(
                    safe,
                    [
                        p.pk,
                        v.pk,
                        p.catalog_sku,
                        v.sku,
                        p.slug,
                        p.kind,
                        p.primary_category.slug,
                        *[getattr(p, k) for k in TEXT],
                        specs,
                        ids(v.values.values_list("pk", flat=True)),
                        v.price,
                        v.stock,
                        images,
                    ],
                )
            )
    return output.getvalue().encode("utf-8-sig")


def parse(raw):
    if len(raw) > 512000 or b"\0" in raw:
        raise ValidationError(_("Invalid CSV size or content."))
    try:
        reader = csv.reader(StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
        if tuple(next(reader, ())) != FIELDS:
            raise ValidationError(_("Use the exact CSV template header."))
        rows = []
        for i, row in enumerate(reader, 2):
            if len(row) != len(FIELDS) or i > 501:
                raise ValidationError(
                    _("Check the column count and 500 row limit at row %(row)s.") % {"row": i}
                )
            rows.append(dict(zip(FIELDS, [v.removeprefix("'") for v in row], strict=True)))
    except (UnicodeError, csv.Error) as exc:
        raise ValidationError(_("Invalid UTF-8 CSV file.")) from exc
    if not rows:
        raise ValidationError(_("The file contains no data rows."))
    return rows


def require(condition, field):
    if not condition:
        raise ValidationError(_("Invalid or conflicting field %(field)s.") % {"field": field})


def number(value, field):
    require(
        value.isascii() and value.isdecimal() and len(value) <= 19 and int(value) < 2**63, field
    )
    return int(value)


def references(raw, field, lock):
    keys = [number(v, field) for v in raw.split("|")] if raw else []
    query = AttributeValue.objects.filter(pk__in=keys).order_by("pk")
    values = list(query.select_for_update() if lock else query)
    require(len(keys) == len(values) == len({v.attribute_id for v in values}), field)
    return values


@transaction.atomic
def plan(rows, *, actor, execute=False, batch="", reason="", expected=None):
    products = {}
    seen = set()
    combinations = set()
    states = []
    summary = []
    existing = [number(r["product_id"], "product_id") for r in rows if r["product_id"]]
    query = Product.objects.filter(pk__in=existing).order_by("pk")
    if execute:
        query = query.select_for_update()
    saved = {p.pk: p for p in query}
    if execute:
        list(Variant.objects.filter(product_id__in=existing).order_by("pk").select_for_update())
    for i, r in enumerate(rows, 2):
        try:
            key = r["parent_sku"]
            sku = r["sku"]
            require(key and sku and key == key.upper() and sku == sku.upper(), "sku")
            require(sku not in seen, "sku")
            seen.add(sku)
            simple = r["kind"] == "simple"
            require(r["kind"] in ("simple", "variable") and simple == (key == sku), "kind")
            categories = Category.objects.select_for_update() if execute else Category.objects
            category = categories.filter(slug=r["category"]).first()
            require(category and category.hierarchy_active(), "category")
            specs = references(r["specifications"], "specifications", execute)
            options = references(r["options"], "options", execute)
            dimensions = {x.attribute_id for x in options}
            require(simple == bool(not options), "options")
            combo = (key, tuple(x.pk for x in options))
            require(combo not in combinations, "options")
            combinations.add(combo)
            price = number(r["price"], "price")
            stock = number(r["stock"], "stock")
            require(price > 0 and stock < 2**31, "price/stock")
            content = {k: r[k] for k in TEXT}
            shared = (
                r["product_id"],
                r["slug"],
                category.pk,
                content,
                r["specifications"],
                dimensions,
                r["kind"],
                r["images"],
            )
            new = not r["product_id"]
            first = key not in products
            if first:
                if new:
                    require(not r["images"] and key not in seen - {sku}, "parent_sku/images")
                    require(not any(p.slug == r["slug"] for p, _ in products.values()), "slug")
                    require(sku_code(key) == key, "parent_sku")
                    p = Product(
                        primary_category=category,
                        slug=r["slug"],
                        kind=r["kind"],
                        selling_enabled=False,
                        **content,
                    )
                else:
                    p = saved.get(number(r["product_id"], "product_id"))
                    require(
                        p
                        and p.catalog_sku == key
                        and p.slug == r["slug"]
                        and p.kind == r["kind"]
                        and p.status != "archived",
                        "product_id",
                    )
                    require(p.primary_category_id == category.pk, "category")
                    require(
                        ids(p.specification_set.values_list("value_id", flat=True))
                        == r["specifications"],
                        "specifications",
                    )
                    require(ids(p.images.values_list("pk", flat=True)) == r["images"], "images")
                    states.append(
                        (
                            p.pk,
                            p.updated_at,
                            p.status,
                            p.selling_enabled,
                            tuple(getattr(p, k) for k in TEXT),
                        )
                    )
                    for field, value in content.items():
                        setattr(p, field, value)
                p.full_clean()
                products[key] = (p, shared)
            else:
                p, previous = products[key]
                require(previous == shared, "parent_sku")
            require(simple or sku not in products, "sku")
            states.append((category.pk, [(x.pk, x.attribute_id, x.name) for x in specs + options]))
            if new:
                require(not r["variant_id"], "variant_id")
                require(sku_code(sku) == sku, "sku")
                v = Variant(product=p, sku=sku, price=price, stock=stock)
                before = (None, None)
            else:
                v = p.variants.filter(pk=number(r["variant_id"], "variant_id"), sku=sku).first()
                require(
                    v and ids(v.values.values_list("pk", flat=True)) == ids(x.pk for x in options),
                    "variant_id/options",
                )
                held = reserved(v.pk)
                require(stock >= held and (not p.development_preview or not stock), "stock")
                states.append((v.pk, v.updated_at, v.price, v.stock, held))
                before = (v.price, v.stock)
                v.price = price
                for discount in p.discounts.filter(kind="fixed", value__gte=price):
                    require(
                        discount.variants.exists()
                        and not discount.variants.filter(pk=v.pk).exists(),
                        "price",
                    )
            summary.append((sku, *before, price, stock, p.title))
            if execute:
                if first:
                    p.save()
                    if new:
                        assign_parent_sku(p, key)
                        p.variation_attributes.set(dimensions)
                        for value in specs:
                            Specification.objects.create(product=p, value=value)
                v.product = p
                meta = dict(actor=actor, source="csv", reason=reason)
                save_variant(v, options, operation=f"{batch}:{i}:price", **meta)
                if not new:
                    adjust_stock(v.pk, quantity=stock, operation=f"{batch}:{i}:stock", **meta)
        except ValidationError as exc:
            raise ValidationError(
                _("Row %(row)s — %(error)s") % {"row": i, "error": " ".join(exc.messages)}
            ) from exc
    digest = hashlib.sha256(repr(states).encode()).hexdigest()
    if execute and digest != expected:
        raise ValidationError(_("Catalog changed. Run a new preview."))
    return digest, summary
