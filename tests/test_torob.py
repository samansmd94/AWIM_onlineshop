import time
from datetime import timedelta

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from django.test import RequestFactory
from django.utils import timezone
from PIL import Image

from apps.catalog.models import Category, Discount, Product
from apps.catalog.services import adjust_stock, restore_archived_product, set_status
from apps.catalog.torob import generate, local_pull
from apps.store.models import StoreSettings
from tests.test_orders import merchandise as merchandise
from tests.test_payments import purchase as purchase
from tests.test_storefront import make_product

pytestmark = pytest.mark.django_db
PAGE = {"page": 1, "sort": "date_added_desc"}


@pytest.fixture
def local(settings, tmp_path):
    settings.TOROB_MODE = "local"
    settings.MEDIA_ROOT = tmp_path
    (tmp_path / "catalog").mkdir()
    Image.new("RGB", (900, 900)).save(tmp_path / "catalog/test.webp")
    return tmp_path


@pytest.fixture
def item(local):
    return make_product(Category.objects.create(name="دسته", slug="item"), "check", stock=4)


def test_price_stock(item):
    p, v = item
    row = generate(PAGE)["products"][0]
    assert row["current_price"] == 100 and row["page_unique"] == str(v.pk)
    assert row["page_url"] == "https://catalog.test/product/check/"
    assert generate({"page_urls": [row["page_url"]]})["products"] == [row]
    assert generate({"page_uniques": [str(v.pk)]})["products"] == [row]
    Discount.objects.create(product=p, kind="fixed", value=10)
    assert generate(PAGE)["products"][0]["current_price"] == 90
    adjust_stock(v.pk, quantity=0)
    out = generate(PAGE)["products"][0]
    assert not out["availability"] and out["current_price"] == 0 and "old_price" not in out
    adjust_stock(v.pk, quantity=2)
    assert generate(PAGE)["products"][0]["availability"]
    StoreSettings.objects.create(suspended=True)
    assert generate(PAGE)["total"] == 0


def test_lifecycle(item, local):
    from apps.accounts.models import User

    admin_user = User.objects.create_superuser("09123456778", password="testpass")
    p, v = item
    set_status(p.pk, "draft")
    assert generate(PAGE)["total"] == 0
    set_status(p.pk, "published")
    assert generate(PAGE)["total"] == 1
    set_status(p.pk, "archived")
    p.refresh_from_db()
    assert not generate({"page_uniques": [str(v.pk)]})["products"]
    restore_archived_product(p.pk, actor=admin_user, expected_version=p.updated_at.isoformat())
    assert not generate(PAGE)["products"]


@pytest.mark.parametrize(
    "changes",
    [
        {"selling_enabled": False},
        {"title": " "},
        {"demo_key": Product.PREVIEW_KEY_PREFIX + "8"},
        {"slug": ""},
    ],
)
def test_hidden(item, changes):
    Product.objects.filter(pk=item[0].pk).update(**changes)
    assert not generate(PAGE)["products"]


def test_media(item, local):
    Image.new("RGB", (599, 900)).save(local / "catalog/test.webp")
    assert not generate(PAGE)["products"]


def test_signed(item, settings):
    key = Ed25519PrivateKey.generate()

    def pull(body, claims=None, signer=key, omit=None, version="1", malformed=False):
        now = int(time.time())
        payload = {"nbf": now - 5, "exp": now + 60, "aud": "catalog.test", **(claims or {})}
        payload.pop(omit, None)
        token = jwt.encode(
            payload,
            signer,
            algorithm="EdDSA",
            headers={"v": 1},
        )
        return local_pull(
            RequestFactory().post(
                "/",
                data=body,
                content_type="application/json",
                HTTP_X_TOROB_TOKEN="malformed" if malformed else token,
                HTTP_X_TOROB_TOKEN_VERSION=version,
            ),
            verification_key=key.public_key(),
        )

    assert pull(PAGE).status_code == 200
    assert pull(PAGE, malformed=True).status_code == 401
    assert pull(PAGE, version="2").status_code == 401
    for claim in ("nbf", "exp", "aud"):
        assert pull(PAGE, omit=claim).status_code == 401
    assert pull(PAGE, signer=Ed25519PrivateKey.generate()).status_code == 401
    for claims in [{"aud": "localhost"}, {"exp": 1}, {"nbf": int(time.time()) + 600}]:
        assert pull(PAGE, claims).status_code == 401
    for bad in [
        {},
        {"page": True, "sort": "date_added_desc"},
        {"page_urls": []},
        {"page_uniques": ["1", "1"]},
        {"cursor": "-1", "sort": "product_id_desc"},
    ]:
        assert pull(bad).status_code == 400
    settings.TOROB_MODE = "disabled"
    assert pull(PAGE).status_code == 404


@pytest.mark.parametrize("event", ["expire", "cancel", "paid"])
def test_reserved(local, purchase, event, monkeypatch):
    from apps.orders.services import release
    from apps.payments.models import MockReceipt
    from apps.payments.services import initiate, verify

    user, order, variant = purchase
    assert not generate(PAGE)["products"][0]["availability"]
    if event == "expire":
        later = order.expires_at + timedelta(seconds=1)
        monkeypatch.setattr(timezone, "now", lambda: later)
    elif event == "cancel":
        release(order.pk, user)
    else:
        attempt = initiate(order.pk, user)
        MockReceipt.objects.create(attempt=attempt, outcome="success")
        verify(attempt)
    assert generate(PAGE)["products"][0]["availability"] == (event != "paid")


def test_variable(local):
    from apps.catalog.models import Attribute, AttributeValue, ProductImage, Variant
    from apps.catalog.services import save_variant

    attribute = Attribute.objects.create(name="رنگ")
    p = Product.objects.create(
        primary_category=Category.objects.create(name="کالا", slug="cat"),
        slug="variable",
        title="نمونه",
        kind="variable",
    )
    p.variation_attributes.add(attribute)
    for name in ("آبی", "قرمز"):
        save_variant(
            Variant(product=p, price=700, stock=4),
            [AttributeValue.objects.create(attribute=attribute, name=name)],
        )
    ProductImage.objects.create(product=p, cover=True, file="catalog/test.webp")
    set_status(p.pk, "published")
    a, b = generate(PAGE)["products"]
    assert a["page_unique"] != b["page_unique"] and a["product_group_id"] == b["product_group_id"]
    assert a["page_url"] != b["page_url"] and a["spec"] != b["spec"]
    v = p.variants.first()
    v.price = 900
    save_variant(v, list(v.values.all()))
    assert generate({"page_uniques": [str(v.pk)]})["products"][0]["current_price"] == 900


def test_cursor(local, django_assert_max_num_queries):
    category = Category.objects.create(name="دسته", slug="fixture")
    for n in range(101):
        make_product(category, f"sample-{n}")
    params = {"sort": "product_id_desc"}
    with django_assert_max_num_queries(27):
        page = generate(params)
    assert len(page["products"]) == 100
    tail = generate({**params, "cursor": page["next_cursor"]})
    assert tail["next_cursor"] is None and len(tail["products"]) == 1
    assert len({x["page_unique"] for x in page["products"] + tail["products"]}) == 101


def test_diagnostics(item, client, settings):
    from django.urls import reverse

    from apps.accounts.models import User

    url = reverse("catalog-discovery")
    assert client.get(url).status_code == 302
    actor = User.objects.create_superuser("09123456770", password="testpass")
    client.post(reverse("admin:login"), {"username": actor.mobile, "password": "testpass"})
    result = client.get(url)
    assert "پیشنهاد معتبر" in result.content.decode()
    assert "no-store" in result["Cache-Control"]
    assert client.post(url).status_code == 405
    settings.TOROB_MODE = "disabled"
    assert "یکپارچه‌سازی غیرفعال است" in client.get(url).content.decode()
    actor.is_superuser = False
    actor.save(update_fields=["is_superuser"])
    assert client.get(url).status_code == 403


def test_complete_traversal(local):
    category = Category.objects.create(name="دسته", slug="walk")
    ids = []
    for size in (0, 1, 100, 101, 305):
        while len(ids) < size:
            _, variant = make_product(category, f"walk-{len(ids)}")
            ids.append(str(variant.pk))
        params = {"sort": "product_id_desc"}
        start = time.perf_counter()
        actual = []
        for _ in range(max(1, (size + 99) // 100)):
            batch = generate(params)
            actual.extend(row["page_unique"] for row in batch["products"])
            params["cursor"] = batch["next_cursor"]
            if not params["cursor"]:
                break
        assert not params["cursor"] and actual == ids[::-1]
        print("Traversal", size, round((time.perf_counter() - start) * 1000, 2), "ms")
        assert generate(PAGE)["total"] == size
    for value in ("0:1", "1:0", None, "1:2:3", 42):
        with pytest.raises(ValueError):
            generate({"sort": "product_id_desc", "cursor": value})
