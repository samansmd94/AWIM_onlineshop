"""Explicit isolated benchmark. Not a production workload or latency guarantee."""

import resource
from hashlib import sha256
from statistics import median
from time import perf_counter
from uuid import uuid4

import pytest
from django.db import connection, transaction
from django.test import Client
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from apps.accounts.models import User
from apps.catalog.models import (
    Attribute,
    AttributeValue,
    Category,
    Product,
    ProductImage,
    Variant,
    VariantValue,
    VariationAttribute,
)
from apps.catalog.portability import export, parse, plan
from apps.catalog.readiness import assess_product


@pytest.mark.django_db
def test_sizes(settings, tmp_path):
    assert connection.vendor == "postgresql" and connection.settings_dict["NAME"].startswith(
        "test_gj_phase6_perf"
    )
    settings.MEDIA_ROOT = tmp_path
    settings.TOROB_MODE = "local"
    (tmp_path / "catalog").mkdir()
    Image.new("RGB", (900, 900)).save(tmp_path / "catalog/item.webp")
    roots = [
        Category.objects.get_or_create(slug="awim-" + key, defaults={"name": key})[0]
        for key in (
            "gifts",
            "fashion",
            "beauty",
            "electronics",
            "sports",
            "bags",
            "home",
            "jewelry",
        )
    ]
    a = Attribute.objects.create(name="طیف")
    values = [AttributeValue.objects.create(attribute=a, name=str(i)) for i in range(3)]
    actor = User.objects.create_superuser("09123456778", password="bench-password")
    staff = Client(HTTP_X_FORWARDED_PROTO="https")
    staff.post(reverse("admin:login"), {"username": actor.mobile, "password": "bench-password"})
    client = Client(HTTP_X_FORWARDED_PROTO="https")
    shopper = Client(HTTP_X_FORWARDED_PROTO="https")
    from tests.test_shopping import customer

    customer(shopper)
    previous = 0
    for size in (100, 1000, 10000):
        products = Product.objects.bulk_create(
            [
                Product(
                    primary_category=roots[i % 8],
                    title=f"محصول نمونه {i}",
                    title_en=f"Product {i}",
                    slug=f"item-{i}",
                    status="published",
                    published_at=timezone.now(),
                    kind="simple" if i % 5 else "variable",
                    reserved_sku=None if i % 5 else f"P-{i}",
                )
                for i in range(previous, size)
            ],
            batch_size=500,
        )
        variable = [p for p in products if p.kind == "variable"]
        VariationAttribute.objects.bulk_create(
            [VariationAttribute(product=p, attribute=a) for p in variable]
        )
        variants = Variant.objects.bulk_create(
            [
                Variant(
                    product=p,
                    sku=f"S-{p.pk}-{j}",
                    signature=sha256(
                        (str(values[j].pk) if p.kind == "variable" else "").encode()
                    ).hexdigest(),
                    price=10000 + p.pk + j,
                    stock=p.pk % 13,
                    low_stock_threshold=2,
                )
                for p in products
                for j in range(3 if p.kind == "variable" else 1)
            ],
            batch_size=500,
        )
        VariantValue.objects.bulk_create(
            [
                VariantValue(variant=v, value=values[int(v.sku[-1])])
                for v in variants
                if v.product.kind == "variable"
            ]
        )
        ProductImage.objects.bulk_create(
            [
                ProductImage(
                    product=p, file="catalog/item.webp", cover=j == 0, position=j, alt=p.title
                )
                for p in products
                for j in range(1 + p.pk % 3)
            ],
            batch_size=500,
        )
        previous = size
        p = products[1]
        subset = Product.objects.filter(kind="simple").order_by("pk")[:20]
        rows = parse(export(subset))
        for r in rows:
            r.update(price="30000", stock="15")
        expected = plan(rows, actor=actor)[0]

        def apply_batch():
            with transaction.atomic():
                plan(
                    rows,
                    actor=actor,
                    reason="benchmark",
                    batch=uuid4().hex,
                    execute=True,
                    expected=expected,
                )
                transaction.set_rollback(True)

        def measure(label, fn):
            times = []
            queries = []
            for i in range(6):
                connection.queries_log.clear()
                with CaptureQueriesContext(connection) as capture:
                    start = perf_counter()
                    result = fn()
                    elapsed = 1000 * (perf_counter() - start)
                if hasattr(result, "status_code"):
                    assert result.status_code == 200, label
                if i:
                    queries.append(len(capture))
                    times.append(elapsed)
            print(
                "BENCH",
                size,
                label,
                int(median(queries)),
                round(median(times), 2),
                round(max(times), 2),
                flush=True,
            )

        for label, url in [
            ("home", "/"),
            ("department", reverse("catalog:department", args=["gifts"])),
            ("search", reverse("catalog:search") + "?q=نمونه"),
            ("combined", reverse("catalog:products") + "?available=1&min=10000&sort=price"),
            ("detail", reverse("catalog:detail", args=[p.slug])),
            ("quick", reverse("catalog:quick", args=[p.slug])),
        ]:
            measure(label, lambda url=url: client.get(url))
        for label, url in [
            ("cart", reverse("cart:page")),
            ("checkout", reverse("orders:start")),
        ]:
            measure(label, lambda url=url: shopper.get(url))
        for label, url in [
            ("admin", reverse("admin:catalog_product_changelist")),
            ("edit", reverse("admin:catalog_product_change", args=[p.pk])),
            ("inventory", reverse("admin:catalog_variant_changelist")),
            ("dashboard", reverse("operations")),
        ]:
            measure(label, lambda url=url: staff.get(url))
        from apps.catalog.discovery import inspect_catalog
        from apps.catalog.torob import generate

        def inspect_all():
            count = sum(row.offer is not None for row in inspect_catalog())
            assert count >= size * 0.79

        measure("eligibility", inspect_all)
        measure("cursor100", lambda: generate({"sort": "product_id_desc"}))
        statements = []

        def record(execute, sql, params, many, context):
            if sql.startswith("SELECT") and "catalog_product" in sql:
                statements.append((sql, params))
            return execute(sql, params, many, context)

        with connection.execute_wrapper(record):
            client.get(reverse("catalog:search") + "?q=نمونه")

        def nodes(plan):
            yield plan["Node Type"] + " " + plan.get("Index Name", plan.get("Relation Name", ""))
            for child in plan.get("Plans", []):
                yield from nodes(child)

        with connection.cursor() as cursor:
            for sql, params in statements:
                cursor.execute("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) " + sql, params)
                report = cursor.fetchone()[0][0]
                print(
                    "PLAN",
                    size,
                    report["Execution Time"],
                    report["Plan"]["Shared Hit Blocks"],
                    sorted(set(nodes(report["Plan"]))),
                )
        measure("readiness", lambda: assess_product(p.pk))
        measure("csv20", lambda: plan(rows, actor=actor))
        measure("export100", lambda: export(Product.objects.order_by("pk")[:100]))
        measure("bulk20", apply_batch)
        print("RSS", size, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, flush=True)
