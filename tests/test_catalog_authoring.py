from concurrent.futures import ThreadPoolExecutor

import pytest
from django.contrib.admin.models import LogEntry
from django.db import connections
from django.urls import reverse
from PIL import Image

from apps.catalog.copies import duplicate_product
from apps.catalog.models import Attribute, AttributeValue, Category, Product, Variant
from apps.catalog.services import save_variant, set_status
from tests.test_catalog_product_admin import staff as staff
from tests.test_storefront import make_product

pytestmark = pytest.mark.django_db


@pytest.fixture
def original(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    (tmp_path / "catalog").mkdir()
    Image.new("RGB", (12, 12)).save(tmp_path / "catalog/test.webp")
    product, _ = make_product(Category.objects.create(name="نمونه", slug="item"), "sample")
    return set_status(product.pk, "archived")


def test_copy(staff, original):
    url = reverse("admin:catalog_product_duplicate", args=[original.pk])
    ticket = staff.get(url).context["ticket"]
    data = {"confirm": "yes", "ticket": ticket}
    assert staff.post(url, data).status_code == 302
    copy = Product.objects.exclude(pk=original.pk).get()
    assert copy.status == "draft" and not copy.selling_enabled and not copy.variants.get().stock
    assert copy.catalog_sku != original.catalog_sku and copy.variants.get().price == 100
    assert copy.images.get().file.name != original.images.get().file.name
    assert LogEntry.objects.count() == 1
    staff.post(url, data)
    assert Product.objects.count() == 2


def test_cleanup(original, tmp_path):
    def fail(obj):
        raise OSError

    with pytest.raises(OSError):
        duplicate_product(original.pk, on_created=fail)
    assert Product.objects.count() == 1 and len(list(tmp_path.rglob("*.webp"))) == 1


def test_private(staff, original):
    url = reverse("admin:catalog_product_preview", args=[original.pk])
    r = staff.get(url, {"lang": "en"})
    assert (
        r.status_code == 200 and "no-store" in r["Cache-Control"] and "noindex" in r["X-Robots-Tag"]
    )
    assert b'dir="ltr"' in r.content and b"data-recent-products" not in r.content
    assert b"detail-purchase" not in r.content and b"<form" not in r.content
    assert staff.get(reverse("catalog:detail", args=[original.slug])).status_code == 404
    staff.logout()
    assert staff.get(url).status_code == 302


@pytest.mark.django_db(transaction=True)
def test_parallel(original):
    def worker(pk):
        try:
            return duplicate_product(pk).catalog_sku
        finally:
            connections.close_all()

    with ThreadPoolExecutor(2) as pool:
        assert len(set(pool.map(worker, [original.pk] * 2))) == 2


def test_variable(original):
    p = Product.objects.create(
        primary_category=original.primary_category, title="متغیر", slug="var", kind="variable"
    )
    attr = Attribute.objects.create(name="رنگ")
    p.variation_attributes.add(attr)
    for name in ["قرمز", "سبز"]:
        save_variant(
            Variant(product=p, price=200, stock=4),
            [AttributeValue.objects.create(attribute=attr, name=name)],
        )
    copy = duplicate_product(p.pk)
    assert copy.variants.count() == 2 and not copy.variants.filter(stock__gt=0).exists()
    assert list(copy.variants.values_list("values", flat=True)) == list(
        p.variants.values_list("values", flat=True)
    )


def test_staff_permissions(staff, original):
    from django.contrib.auth.models import Permission

    from apps.accounts.models import User

    user = User.objects.get(is_superuser=True)
    user.is_superuser = False
    user.save(update_fields=["is_superuser"])
    preview = reverse("admin:catalog_product_preview", args=[original.pk])
    duplicate = reverse("admin:catalog_product_duplicate", args=[original.pk])
    assert staff.get(preview).status_code == 403
    user.user_permissions.add(Permission.objects.get(codename="view_product"))
    assert staff.get(preview).status_code == 200
    assert staff.get(duplicate).status_code == 403
    user.user_permissions.add(Permission.objects.get(codename="add_product"))
    ticket = staff.get(duplicate).context["ticket"]
    user.user_permissions.clear()
    assert staff.post(duplicate, {"ticket": ticket, "confirm": "yes"}).status_code == 403
    assert Product.objects.count() == 1


def test_incomplete_preview(original, staff):
    p = Product.objects.create(
        primary_category=original.primary_category,
        title="نمونه",
        slug="empty",
        demo_key=Product.PREVIEW_KEY_PREFIX + "sample",
    )
    copy = duplicate_product(p.pk)
    assert copy.development_preview and not copy.selling_enabled and not copy.variants.exists()
    assert staff.get(reverse("admin:catalog_product_preview", args=[copy.pk])).status_code == 200


def test_storage_failure(original, monkeypatch):
    def fail(*args, **kwargs):
        raise OSError

    monkeypatch.setattr(original.images.get().file.storage, "save", fail)
    with pytest.raises(OSError):
        duplicate_product(original.pk)
    assert Product.objects.count() == 1


def test_replay_after_rename(staff, original):
    url = reverse("admin:catalog_product_duplicate", args=[original.pk])
    data = {"confirm": "yes", "ticket": staff.get(url).context["ticket"]}
    assert staff.post(url, dict(data, ticket=data["ticket"] + "x")).status_code == 403
    result = staff.post(url, data)
    copy = Product.objects.exclude(pk=original.pk).get()
    assert staff.get(result.url).status_code == 200
    assert (
        staff.post(reverse("admin:catalog_product_duplicate", args=[copy.pk]), data).status_code
        == 403
    )
    Product.objects.filter(pk=copy.pk).update(slug="renamed")
    staff.post(url, data)
    assert Product.objects.count() == 2 and LogEntry.objects.count() == 1
    data["ticket"] = staff.get(url).context["ticket"]
    staff.post(url, data)
    assert Product.objects.count() == 3
    data["ticket"] = staff.get(url).context["ticket"]
    original.save()
    staff.post(url, data)
    assert Product.objects.count() == 3


@pytest.mark.django_db(transaction=True)
def test_parallel_ticket(staff, original):
    from django.test import Client

    url = reverse("admin:catalog_product_duplicate", args=[original.pk])
    ticket = staff.get(url).context["ticket"]

    def worker(_):
        try:
            client = Client()
            client.cookies = staff.cookies.copy()
            return client.post(url, {"confirm": "yes", "ticket": ticket}).status_code
        finally:
            connections.close_all()

    with ThreadPoolExecutor(2) as pool:
        assert list(pool.map(worker, range(2))) == [302, 302]
    assert Product.objects.count() == 2 and LogEntry.objects.count() == 1


@pytest.mark.parametrize("status", ["draft", "archived"])
def test_discovery(staff, original, status):
    from django.db import connection
    from django.test import Client
    from django.test.utils import CaptureQueriesContext

    category = Category.objects.get_or_create(slug="awim-gifts", defaults={"name": "گروه"})[0]
    hidden, _ = make_product(category, "secret-item", "پنهانی", publish=False)
    if status == "archived":
        set_status(hidden.pk, status)
    visible, _ = make_product(category, "visible")
    with CaptureQueriesContext(connection) as queries:
        response = staff.get(reverse("admin:catalog_product_preview", args=[hidden.pk]))
    assert response.status_code == 200 and "private" in response["Cache-Control"]
    assert not any(q["sql"].startswith(("INSERT", "UPDATE", "DELETE")) for q in queries)
    public = Client()
    for route in ("detail", "quick", "selection"):
        assert public.get(reverse("catalog:" + route, args=[hidden.slug])).status_code == 404
    for name, args, params in [
        ("catalog:department", ["gifts"], {}),
        ("catalog:search", [], {"q": hidden.title}),
        ("catalog:recent", [], {"product": hidden.slug}),
        ("catalog:detail", [visible.slug], {}),
        ("catalog:suggestions", [], {"q": hidden.title}),
        ("sitemap", [], {}),
    ]:
        page = public.get(reverse(name, args=args), params)
        assert page.status_code == 200
        assert reverse("catalog:detail", args=[hidden.slug]).encode() not in page.content


def test_translation_queue(staff, original):
    url = reverse("admin:catalog_product_changelist")
    assert staff.get(url, {"english": "missing"}).context["cl"].result_count == 1
    original.primary_category.name_en = "Sample"
    original.primary_category.save()
    original.title_en = "Test"
    original.save()
    original.images.update(alt_en="Photo")
    assert staff.get(url, {"english": "ready"}).context["cl"].result_count == 1
    form = staff.get(reverse("admin:catalog_product_add")).context["adminform"].form
    assert form.fields["title_en"].widget.attrs["dir"] == "ltr"
    assert form.fields["title"].widget.attrs["dir"] == "rtl"


def test_renditions(original, tmp_path, staff):
    from io import StringIO

    from django.core.management import call_command

    from apps.catalog.renditions import path

    name = original.images.get().file.name
    Image.new("RGB", (1000, 800)).save(tmp_path / name)
    original_bytes = (tmp_path / name).read_bytes()
    (tmp_path / "unknown").touch()
    report = StringIO()
    call_command("catalog_media", stdout=report)
    assert "uncertain 'unknown'" in report.getvalue() and not (tmp_path / "renditions").exists()
    for _ in range(2):
        call_command("catalog_media", generate=True, stdout=report)
    assert (tmp_path / name).read_bytes() == original_bytes
    assert len(list((tmp_path / "renditions").rglob("*.webp"))) == 3
    response = staff.get(reverse("admin:catalog_product_preview", args=[original.pk]))
    for w in (96, 800):
        assert path(name, w).encode() in response.content
    assert (tmp_path / "unknown").exists()
