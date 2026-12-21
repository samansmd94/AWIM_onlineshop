from unittest.mock import patch

from django.db import OperationalError
from django.urls import reverse


def test_health_liveness(client):
    response = client.get(reverse("health-live"))
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert "no-store" in response["Cache-Control"]
    assert response["X-Robots-Tag"] == "noindex, follow"
    assert client.post(reverse("health-live")).status_code == 405


def test_health_readiness_failure(client):
    with patch("config.health.connection.cursor", side_effect=OperationalError("secret")):
        response = client.get(reverse("health-ready"))
    assert response.status_code == 503
    assert response.json() == {"status": "unavailable"}


def test_health_readiness_success(client):
    with patch("config.health.connection.cursor") as cursor:
        response = client.get(reverse("health-ready"))
    assert response.status_code == 200
    cursor.return_value.__enter__.return_value.execute.assert_called_once_with("SELECT 1")


def test_production_proxy_opt_in_and_disabled_services(monkeypatch):
    import importlib.util
    from pathlib import Path

    monkeypatch.setenv("DJANGO_SECRET_KEY", "synthetic-only")
    monkeypatch.setenv("OTP_DIGEST_SECRET", "x" * 40)
    monkeypatch.setenv("POSTGRES_PASSWORD", "synthetic-only")
    monkeypatch.setenv("DJANGO_ALLOWED_HOSTS", "localhost")
    monkeypatch.delenv("PAYMENT_MODE", raising=False)
    monkeypatch.delenv("ZARINPAL_NETWORK_ENABLED", raising=False)
    monkeypatch.setenv("PUBLIC_INDEXING_ENABLED", "0")
    monkeypatch.delenv("DJANGO_TRUST_UNIX_PROXY", raising=False)
    monkeypatch.setenv("DJANGO_HSTS_SECONDS", "0")

    def load():
        spec = importlib.util.spec_from_file_location(
            "config.settings.stage3_probe",
            Path(__file__).resolve().parents[1] / "config/settings/production.py",
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    default = load()
    assert not hasattr(default, "SECURE_PROXY_SSL_HEADER")
    assert default.SECURE_SSL_REDIRECT and default.SESSION_COOKIE_SECURE
    assert default.CSRF_COOKIE_SECURE
    assert not default.OTP_CONSOLE_SMS and not default.PAYMENT_ALLOW_MOCK
    assert not default.ZARINPAL_NETWORK_ENABLED
    assert default.PAYMENT_MODE == "disabled"
    monkeypatch.setenv("DJANGO_TRUST_UNIX_PROXY", "1")
    assert load().SECURE_PROXY_SSL_HEADER == ("HTTP_X_FORWARDED_PROTO", "https")


def test_variable_product_structured_data(client, settings, db):
    import json
    import re

    from apps.accounts.models import User
    from apps.catalog.models import (
        Attribute,
        AttributeValue,
        Category,
        Discount,
        Product,
        ProductImage,
        Variant,
    )
    from apps.catalog.services import save_variant, set_status
    from apps.reviews.services import moderate, submit
    from tests.test_reviews import purchase_fixture

    category = Category.objects.create(name="دسته", slug="structured")
    attribute = Attribute.objects.create(name="رنگ")
    red = AttributeValue.objects.create(attribute=attribute, name="قرمز")
    blue = AttributeValue.objects.create(attribute=attribute, name="آبی")
    product = Product.objects.create(
        primary_category=category, slug="structured", title="محصول", kind="variable"
    )
    product.variation_attributes.add(attribute)
    first = save_variant(Variant(product=product, price=250000, stock=3), [red])
    second = save_variant(Variant(product=product, price=300000, stock=0), [blue])
    ProductImage.objects.create(product=product, file="catalog/test.webp", cover=True, alt="محصول")
    set_status(product.pk, Product.Status.PUBLISHED)
    discount = Discount.objects.create(product=product, kind="percent", value=20)
    discount.variants.add(first)
    user = User.objects.create_user("09123456789")
    actor = User.objects.create_superuser("09123456788", password="test-password")
    purchase_fixture(user, first)
    review = submit(user, product, 4)
    moderate(actor, review.pk, "approve", review.revisions.first().pk)
    settings.PUBLIC_SITE_ORIGIN = "https://example.test"
    settings.PUBLIC_INDEXING_ENABLED = True
    url = reverse("catalog:detail", args=[product.slug])
    response = client.get(url)
    assert response.status_code == 200
    data = json.loads(
        re.search(
            r'<script type="application/ld\+json">(.*?)</script>', response.content.decode()
        ).group(1)
    )
    node = next(item for item in data if item["@type"] == "Product")
    offers = {offer["sku"]: offer for offer in node["offers"]}
    assert offers[first.sku]["price"] == 2000000
    assert offers[second.sku]["price"] == 3000000
    assert offers[first.sku]["availability"].endswith("/InStock")
    assert offers[second.sku]["availability"].endswith("/OutOfStock")
    assert all(offer["priceCurrency"] == "IRR" for offer in offers.values())
    assert node["aggregateRating"]["ratingValue"] == 4
    assert node["aggregateRating"]["ratingCount"] == 1
    assert node["url"] == settings.PUBLIC_SITE_ORIGIN + url
    assert client.get(url, {"variant": first.pk})["X-Robots-Tag"] == "noindex, follow"
