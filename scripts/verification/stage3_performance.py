"""Explicit opt-in pytest benchmark; only a fresh named isolated test DB.

Run POSTGRES_DB=gj_stage3_verify_<unique> uv run --locked pytest -q -s
-c pyproject.toml scripts/verification/stage3_performance.py.
"""

import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from statistics import median
from unittest.mock import patch

import pytest
from django.db import connection, connections
from django.db.models import OuterRef, Subquery
from django.test import Client
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.catalog import views
from apps.catalog.listing import matching_variants
from apps.catalog.models import (
    Attribute,
    AttributeValue,
    Category,
    Discount,
    Product,
    ProductImage,
    Variant,
)
from apps.catalog.queries import public_products
from apps.catalog.services import save_variant, set_status
from apps.orders.services import create_order, digest
from apps.orders.services import review as quote
from apps.reviews.services import moderate, submit
from apps.shipping.models import City, Province, ProvinceRate
from tests.test_orders import setup_customer
from tests.test_reviews import purchase_fixture
from tests.test_shopping import customer


@pytest.mark.django_db(transaction=True)
def test_extended_perf():
    assert connection.settings_dict["NAME"].startswith("test_gj_stage3_verify_")
    category = Category.objects.create(name="آزمایشی", slug="perf")
    a = Attribute.objects.create(name="رنگ")
    values = [AttributeValue.objects.create(attribute=a, name=f"رنگ {i}") for i in range(3)]
    province = Province.objects.create(name="آزمایش")
    city = City.objects.create(province=province, name="شهر")
    ProvinceRate.objects.create(province=province, fee=20)
    admin_user = User.objects.create_superuser("09123456788", password="test-password")
    products = []
    for i in range(200):
        p = Product.objects.create(
            primary_category=category, slug=f"perf-{i}", title=f"انگشتر {i}", kind="variable"
        )
        p.variation_attributes.add(a)
        variants = [
            save_variant(Variant(product=p, price=1000 + i * 10 + j * 100, stock=5), [v])
            for j, v in enumerate(values)
        ]
        ProductImage.objects.create(product=p, file="catalog/test.webp", cover=True, alt="آزمایش")
        set_status(p.pk, Product.Status.PUBLISHED)
        Discount.objects.create(product=p, kind="percent" if i % 2 else "fixed", value=10)
        products.append((p, variants))
    for i in range(100):
        u = User.objects.create_user(f"0910000{i:04d}", mobile_verified_at=timezone.now())
        p, vs = products[i]
        purchase_fixture(u, vs[0])
        r = submit(u, p, 4)
        moderate(admin_user, r.pk, "approve", r.revisions.first().pk)
        address = setup_customer(u, vs[1], city)
        create_order(u, address.pk, uuid.uuid4(), digest(quote(u, address.pk)))
    client = Client()
    u = customer(client)
    address = setup_customer(u, products[0][1][2], city)
    purchase_fixture(u, products[0][1][0])
    r = submit(u, products[0][0], 5)
    moderate(admin_user, r.pk, "approve", r.revisions.first().pk)
    session = client.session
    session["checkout_address"] = address.pk
    session.save()
    staff = Client()
    assert (
        staff.post(
            reverse("admin:login"), {"username": admin_user.mobile, "password": "test-password"}
        ).status_code
        == 302
    )
    paths = [
        ("listing", client, reverse("catalog:products") + "?available=1&rating=4"),
        ("offset", client, reverse("catalog:products") + "?page=10&sort=price"),
        ("detail", client, reverse("catalog:detail", args=[products[0][0].slug])),
        ("cart", client, reverse("cart:page")),
        ("checkout", client, reverse("orders:checkout", args=["review"])),
        ("orders", client, reverse("orders:history")),
        ("reviews", client, reverse("reviews:history")),
        ("admin", staff, reverse("admin:orders_order_changelist")),
    ]
    for label, c, url in paths:
        warm = c.get(url)
        assert warm.status_code == 200, (label, warm.status_code)
        timing = []
        qs = []
        cards = []
        for _ in range(3):
            with (
                CaptureQueriesContext(connection) as ctx,
                patch.object(views, "card", wraps=views.card) as mocked,
            ):
                t = time.perf_counter()
                response = c.get(url)
                timing.append((time.perf_counter() - t) * 1000)
            assert response.status_code == 200
            qs.append(len(ctx))
            cards.append(mocked.call_count)
        print(
            "PERF",
            label,
            round(median(timing), 2),
            round(min(timing), 2),
            round(max(timing), 2),
            qs,
            cards,
            flush=True,
        )
    variants = matching_variants(
        at=timezone.now(), selected_ids=set(), available=True, discounted=True, low=None, high=None
    )
    qs = (
        public_products()
        .annotate(
            listing_min=Subquery(
                variants.filter(product_id=OuterRef("pk"))
                .order_by("listing_price", "pk")
                .values("listing_price")[:1]
            )
        )
        .filter(listing_min__isnull=False)
        .order_by("listing_min", "pk")
    )
    plan = qs[180:200].explain(analyze=True, buffers=True)
    print("PLAN", plan, flush=True)

    def concurrent_request(_):
        try:
            t = time.perf_counter()
            response = Client().get(reverse("catalog:products") + "?available=1")
            assert response.status_code == 200
            return (time.perf_counter() - t) * 1000
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=4) as pool:
        times = list(pool.map(concurrent_request, range(8)))
    print(
        "CONCURRENT",
        round(median(times), 2),
        round(min(times), 2),
        round(max(times), 2),
        flush=True,
    )
