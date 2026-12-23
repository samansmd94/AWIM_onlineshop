"""In-process v3 rehearsal. No URL registration, outbound client or live mode."""

import json
import re
from itertools import islice

import jwt
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from django.conf import settings
from django.db import connection, transaction
from django.http import JsonResponse
from django.views.decorators.cache import never_cache

from .discovery import inspect_catalog
from .models import Product


def serialize(item):
    result = dict(
        page_unique=str(item.variant),
        product_group_id=str(item.product),
        page_url=item.url,
        title=item.title,
        current_price=item.effective if item.quantity else 0,
        availability=item.quantity > 0,
        image_links=list(item.images),
        spec=item.attributes,
        date_added=item.created,
        category_name=item.category[:200],
    )
    if item.description:
        result["short_desc"] = item.description[:500]
    if item.quantity and item.regular > item.effective:
        result["old_price"] = item.regular
    return result


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError
    return dict(pairs)


def selection(params):
    if not isinstance(params, dict):
        raise ValueError
    keys = set(params)
    if keys in ({"page_urls"}, {"page_uniques"}):
        values = next(iter(params.values()))
        if (
            not isinstance(values, list)
            or not 1 <= len(values) <= 100
            or not all(
                isinstance(v, str) and 0 < len(v) <= (1500 if "page_urls" in keys else 200)
                for v in values
            )
            or len(set(values)) != len(values)
        ):
            raise ValueError
        return ("url" if "page_urls" in keys else "id"), set(values)
    if (
        keys == {"page", "sort"}
        and params["sort"] == "date_added_desc"
        and type(params["page"]) is int
        and params["page"] >= 1
    ):
        return "page", params["page"]
    if keys in ({"sort"}, {"sort", "cursor"}) and params["sort"] == "product_id_desc":
        if "cursor" not in keys:
            return "cursor", None
        cursor = params["cursor"]
        if not isinstance(cursor, str) or not re.fullmatch(
            r"[1-9][0-9]{0,17}:[1-9][0-9]{0,17}", cursor
        ):
            raise ValueError
        return "cursor", tuple(map(int, cursor.split(":")))
    raise ValueError


def generate(params):
    if settings.TOROB_MODE != "local":
        raise ValueError
    standalone = not connection.in_atomic_block
    with transaction.atomic():
        if standalone:
            with connection.cursor() as cursor:
                cursor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        return _generate(params)


def _generate(params):
    kind, value = selection(params)
    query = (
        Product.objects.order_by("-created_at", "-pk")
        if kind == "page"
        else Product.objects.order_by("-pk")
    )
    if kind == "cursor" and value:
        query = query.filter(pk__lte=value[0])
    offers = (r.offer for r in inspect_catalog(query) if r.offer)
    result = dict(
        api_version="torob_api_v3", total=None, max_pages=None, next_cursor=None, products=[]
    )
    if kind == "cursor":
        if value:
            offers = (o for o in offers if o.product < value[0] or o.variant > value[1])
        batch = list(islice(offers, 101))
        result["products"] = [serialize(o) for o in batch[:100]]
        if len(batch) > 100:
            result["next_cursor"] = f"{batch[99].product}:{batch[99].variant}"
        return result
    total = 0
    start = 0
    if kind == "page":
        result["current_page"] = value
        start = (value - 1) * 100
    else:
        offers = (o for o in offers if (o.url if kind == "url" else str(o.variant)) in value)
    for offer in offers:
        if start <= total < start + 100:
            result["products"].append(serialize(offer))
        total += 1
    result.update(total=total, max_pages=(total + 99) // 100)
    return result


@never_cache
def local_pull(request, *, verification_key):
    if settings.TOROB_MODE != "local" or not isinstance(verification_key, Ed25519PublicKey):
        return JsonResponse({}, status=404)
    if request.method != "POST":
        return JsonResponse({}, status=405)
    token = request.headers.get("X-Torob-Token", "")
    try:
        if request.headers.get("X-Torob-Token-Version") != "1" or len(token) > 4096:
            raise ValueError
        header = jwt.get_unverified_header(token)
        if header.get("v") != 1 or header.get("typ") != "JWT":
            raise ValueError
        jwt.decode(
            token,
            verification_key,
            algorithms=["EdDSA"],
            audience="catalog.test",
            options={"require": ["aud", "exp", "nbf"], "strict_aud": True},
        )
    except (jwt.PyJWTError, ValueError, TypeError, OverflowError):
        return JsonResponse({"error": "Unauthorized"}, status=401)
    try:
        if (
            request.content_type != "application/json"
            or int(request.META.get("CONTENT_LENGTH") or 0) > 32768
        ):
            raise ValueError
        body = request.read(32769)
        if len(body) > 32768:
            raise ValueError
        params = json.loads(body.decode(), object_pairs_hook=unique)
        selection(params)
    except (ValueError, RecursionError):
        return JsonResponse({"error": "Invalid request"}, status=400)
    return JsonResponse(generate(params), json_dumps_params={"ensure_ascii": False})
