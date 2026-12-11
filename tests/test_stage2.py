import json
import re

import pytest
from django.contrib.admin import AdminSite
from django.core.exceptions import ImproperlyConfigured
from django.test import RequestFactory
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.catalog.models import Category, Discount
from apps.catalog.services import effective_price
from apps.orders.admin import OrderAdmin, PaymentQueueFilter
from apps.orders.models import Order
from apps.orders.services import advance_fulfillment
from apps.reviews.services import evidence_for
from config.seo import public_origin
from tests.test_reviews import purchase_fixture
from tests.test_storefront import make_product

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize(
    "kwargs,allowed",
    [
        ({}, True),
        ({"provider": "zarinpal", "environment": "sandbox"}, True),
        ({"provider": "zarinpal", "environment": "production"}, False),
        ({"provider": "mock", "environment": "sandbox"}, False),
        ({"amount": 101}, False),
        ({"currency": "IRR"}, False),
        ({"reservation": "active"}, False),
        ({"state": "unknown"}, False),
        ({"payment": "refunded"}, False),
    ],
)
def test_shared_payment_policy(kwargs, allowed):
    from apps.cart.services import ShoppingError

    category = Category.objects.create(name="دسته", slug="test")
    product, variant = make_product(category, "product")
    customer = User.objects.create_user("09123456789")
    actor = User.objects.create_superuser("09123456788", password="test-password")
    item = purchase_fixture(customer, variant, fulfillment="pending", **kwargs)
    request = RequestFactory().get("/admin/", {"payment_queue": "ready"})
    request.user = actor
    model_admin = OrderAdmin(Order, AdminSite())
    queue = PaymentQueueFilter(request, {"payment_queue": ["ready"]}, Order, model_admin)
    assert queue.queryset(request, Order.objects.all()).filter(pk=item.order_id).exists() == allowed
    assert bool(evidence_for(customer, product)) == allowed
    if allowed:
        assert advance_fulfillment(item.order_id, actor, "confirmed").fulfillment == "confirmed"
    else:
        with pytest.raises(ShoppingError):
            advance_fulfillment(item.order_id, actor, "confirmed")


def test_private_and_public_metadata(client, settings):
    category = Category.objects.create(name="دسته", slug="test")
    product, _ = make_product(category, "product", title="محصول </script>", price=250000)
    _, _ = make_product(category, "draft", publish=False)
    url = reverse("catalog:detail", args=[product.slug])
    response = client.get(url)
    assert response["X-Robots-Tag"] == "noindex, follow"
    assert "no-store" in response["Cache-Control"]
    assert "private" in response["Cache-Control"]
    assert "Cookie" in response["Vary"] and "HX-Request" in response["Vary"]
    assert b'rel="canonical"' not in response.content
    settings.PUBLIC_SITE_ORIGIN = "https://example.test"
    settings.PUBLIC_INDEXING_ENABLED = True
    response = client.get(url)
    assert "X-Robots-Tag" not in response
    body = response.content.decode()
    data = json.loads(
        re.search(r'<script type="application/ld\+json">(.*?)</script>', body).group(1)
    )
    node = next(n for n in data if n["@type"] == "Product")
    assert node["offers"]["price"] == 2500000
    assert node["offers"]["priceCurrency"] == "IRR"
    assert "aggregateRating" not in node
    assert node["name"] == product.title
    assert r"\u003c/script\u003e" in body
    assert 'rel="canonical" href="https://example.test' in body
    assert client.get(url, {"rating": 5})["X-Robots-Tag"] == "noindex, follow"
    fragment = client.get(
        url, {"rating": 5}, HTTP_HX_REQUEST="true", HTTP_HX_TARGET="review-results"
    )
    assert b'id="review-results"' in fragment.content
    assert b"<html" not in fragment.content and b'id="reviews"' not in fragment.content
    assert fragment["X-Robots-Tag"] == "noindex, follow"
    assert client.get("/account/")["X-Robots-Tag"] == "noindex, follow"
    sitemap = client.get("/sitemap.xml").content.decode()
    assert "/product/product/" in sitemap and "/product/draft/" not in sitemap
    assert "/account/" not in sitemap
    assert "https://example.test/sitemap.xml" in client.get("/robots.txt").content.decode()


@pytest.mark.parametrize(
    "value",
    [
        "http://example.test",
        "https://user@example.test",
        "https://example.test/path",
        "https://example.test?x=1",
    ],
)
def test_invalid_origin(value):
    with pytest.raises(ImproperlyConfigured):
        public_origin(value)


def test_catalog_price_equivalence(client):
    category = Category.objects.create(name="دسته", slug="test")
    at = timezone.now()
    expected = []
    for i, price in enumerate([1, 2, 3, 99, 101, 199, 250000]):
        product, variant = make_product(category, f"p{i}", price=price)
        Discount.objects.create(product=product, kind="percent", value=50, starts_at=at)
        Discount.objects.create(product=product, kind="fixed", value=2)
        effective = effective_price(variant, at=at)
        expected.append((product.pk, effective.effective, effective.discount_amount))
    response = client.get(reverse("catalog:products"), {"sort": "price"})
    actual = [(x["product"].pk, x["price"].effective) for x in response.context["page"]]
    assert actual == [
        (pk, price) for pk, price, _ in sorted(reversed(expected), key=lambda row: row[1])
    ]
    response = client.get(reverse("catalog:offers"))
    assert {x["product"].pk for x in response.context["page"]} == {
        pk for pk, _, discount in expected if discount
    }


@pytest.mark.parametrize(
    "invalid",
    [
        {"provider": "mock", "environment": "sandbox"},
        {"provider": "zarinpal", "environment": "production"},
        {"amount": 101},
        {"currency": "IRR"},
        {"reservation": "active"},
        {"state": "unknown"},
        {"fulfillment": "expired"},
    ],
)
def test_trigger_matches_orm_for_invalid_alternatives(invalid):
    from apps.reviews.services import moderate, overview, submit

    category = Category.objects.create(name="دسته", slug="test")
    product, variant = make_product(category, "product")
    customer = User.objects.create_user("09123456789")
    actor = User.objects.create_superuser("09123456788", password="test-password")
    original = purchase_fixture(customer, variant)
    review = submit(customer, product, 5)
    moderate(actor, review.pk, "approve", review.revisions.first().pk)
    purchase_fixture(customer, variant, **invalid)
    original.order.payment = "refunded"
    original.order.save(update_fields=["payment"])
    review.refresh_from_db()
    assert evidence_for(customer, product) is None
    assert review.published_id is None
    assert review.evidence_id == original.pk
    assert review.history.filter(action="invalidate").exists()
    assert overview(product)["count"] == 0
