"""Bounded search across public catalog metadata."""

import re

from django.db.models import Case, CharField, Exists, F, Func, OuterRef, Q, Value, When

from .models import TEXT_MAP, Specification, Variant, normalized

SEPARATORS = "\u200c‐‑–—-_/.,،"
SOURCE = "".join(map(chr, TEXT_MAP)) + SEPARATORS
TARGET = SOURCE.translate(TEXT_MAP).translate(str.maketrans(dict.fromkeys(SEPARATORS, " ")))


def search_text(value):
    return normalized(value[:120].translate(str.maketrans(dict.fromkeys(SEPARATORS, " "))))


def normalized_field(name):
    translated = Func(
        F(name), Value(SOURCE), Value(TARGET), function="translate", output_field=CharField()
    )
    return Func(translated, Value(r"\s+"), Value(" "), Value("g"), function="regexp_replace")


def typo_pattern(token):
    """Match one alphabetic edit within a complete title word."""
    if not 4 <= len(token) <= 24 or not token.isalpha():
        return None
    alternatives = set()
    for i in range(len(token)):
        alternatives.add(re.escape(token[:i] + token[i + 1 :]))
        if i + 1 < len(token):
            alternatives.add(re.escape(token[:i] + token[i + 1] + token[i] + token[i + 2 :]))
    for i in range(len(token) + 1):
        alternatives.add(re.escape(token[:i]) + "[[:alpha:]]" + re.escape(token[i:]))
    return r"\m(?:" + "|".join(sorted(alternatives)) + r")\M"


def matching_products(products, query):
    products = products.alias(
        indexed_title=normalized_field("title"),
        english_title=normalized_field("title_en"),
        english_summary=normalized_field("summary_en"),
        english_description=normalized_field("description_en"),
        indexed_summary=normalized_field("summary"),
        indexed_description=normalized_field("description"),
        indexed_sku=normalized_field("reserved_sku"),
    )
    specs = Specification.objects.filter(product_id=OuterRef("pk")).alias(
        indexed_value=normalized_field("value__name"),
        english_value=normalized_field("value__name_en"),
    )
    variants = Variant.objects.filter(product_id=OuterRef("pk"), active=True).alias(
        indexed_variant=normalized_field("sku")
    )
    tokens = query.split()[:12]
    if not tokens:
        return products.none()
    edit_count = Value(0)
    for token in tokens:
        exact = (
            Q(indexed_title__icontains=token)
            | Q(english_title__icontains=token)
            | Q(english_summary__icontains=token)
            | Q(english_description__icontains=token)
            | Q(indexed_summary__icontains=token)
            | Q(indexed_description__icontains=token)
            | Q(indexed_sku__icontains=token)
            | Q(
                Exists(
                    specs.filter(
                        Q(indexed_value__icontains=token) | Q(english_value__icontains=token)
                    )
                )
            )
            | Q(Exists(variants.filter(indexed_variant__icontains=token)))
        )
        pattern = typo_pattern(token)
        if pattern:
            products = products.filter(
                exact | Q(indexed_title__iregex=pattern) | Q(english_title__iregex=pattern)
            )
            edit_count += Case(When(exact, then=Value(0)), default=Value(1))
        else:
            products = products.filter(exact)
    products = products.alias(search_edits=edit_count).filter(search_edits__lte=1)
    return products.alias(
        search_rank=Case(
            When(
                Q(indexed_title__iexact=query)
                | Q(english_title__iexact=query)
                | Q(indexed_sku__iexact=query)
                | Exists(variants.filter(indexed_variant__iexact=query)),
                then=Value(0),
            ),
            When(Exists(specs.filter(indexed_value__iexact=query)), then=Value(1)),
            When(
                Q(indexed_title__istartswith=query) | Q(english_title__istartswith=query),
                then=Value(2),
            ),
            When(
                Q(indexed_title__icontains=query) | Q(english_title__icontains=query), then=Value(3)
            ),
            default=Value(4),
        )
    ).order_by("search_edits", "search_rank", "-published_at", "pk")
