import json
from io import StringIO

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.urls import reverse
from PIL import Image

from apps.catalog.awim_curated import CURATED
from apps.catalog.models import Category, Product, ProductImage
from apps.catalog.queries import public_products
from apps.wishlist.models import WishlistItem


def manifest_for_test(tmp_path):
    products = []
    for department, concepts in CURATED.items():
        for concept in concepts:
            photo = f"{department}-{concept.key}.webp"
            Image.new("RGB", (20, 20)).save(tmp_path / photo)
            products.append(
                {
                    "department": department,
                    "slug": f"{department}-{concept.key}",
                    "category": concept.category,
                    "title": concept.title,
                    "brand_or_supplier": "تأمین‌کننده آزمون",
                    "model": f"test-{department}-{concept.key}",
                    "summary": "خلاصه آزمون",
                    "description": "شرح آزمون",
                    "availability": "وضعیت آزمون",
                    "iranian_product_url": "https://example.test/product",
                    "specifications": {"رنگ": "سبز"},
                    "iranian_price": {
                        "url": "https://example.test/price",
                        "retailer": "test",
                        "observed": 1290000,
                        "unit": "IRR",
                        "toman": 129000,
                        "observed_at": "2026-12-15T12:30:00+03:30",
                    },
                    "gallery_limitation": "test gallery",
                    "gallery": [
                        {
                            "file": photo,
                            "alt": "تصویر آزمون",
                            "genuine_exact_product": True,
                            "approved_for_storefront": True,
                            "source_url": "https://example.test/photo",
                            "rights": "test fixture",
                            "permission_evidence": "test fixture",
                        }
                    ],
                }
            )
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps({"products": products}), encoding="utf-8")
    return path, products


@pytest.mark.django_db
def test_replacement_dry_run_atomic_cleanup_and_replay(
    settings, tmp_path, django_user_model, client
):
    settings.MEDIA_ROOT = tmp_path / "media"
    manifest, _ = manifest_for_test(tmp_path)
    category = Category.objects.create(slug="test-fixture", name="آزمون")
    old, protected = [
        Product.objects.create(
            demo_key=key,
            slug=key,
            primary_category=category,
            title=key,
            status=Product.Status.PUBLISHED,
        )
        for key in ("awim-demo-electronics-01", "demo-rings-01")
    ]
    ordinary = Product.objects.create(slug="ordinary", primary_category=category, title="عادی")
    shared_name = "catalog/shared-test.webp"
    shared = settings.MEDIA_ROOT / shared_name
    shared.parent.mkdir(parents=True)
    Image.new("RGB", (20, 20)).save(shared)
    for product in (old, ordinary):
        ProductImage.objects.create(product=product, file=shared_name, alt="آزمون", cover=True)
    owner = django_user_model.objects.create(mobile="09123456789")
    wish = WishlistItem.objects.create(customer=owner, product=protected)
    opts = {"replacement_manifest": str(manifest)}
    with pytest.raises(CommandError, match="Run --dry-run"):
        call_command("load_awim_demo", **opts)
    out = StringIO()
    call_command("load_awim_demo", dry_run=True, stdout=out, **opts)
    assert "delete 1; archive/retain 1" in out.getvalue()
    assert Product.objects.count() == 3 and list(settings.MEDIA_ROOT.rglob("*.webp")) == [shared]
    call_command("load_awim_demo", confirm_replacement=True, stdout=StringIO(), **opts)
    assert not Product.objects.filter(pk=old.pk).exists()
    assert ProductImage.objects.get(product=ordinary).file.name == shared_name
    assert shared.is_file()
    protected.refresh_from_db()
    assert protected.status == Product.Status.ARCHIVED
    assert WishlistItem.objects.filter(pk=wish.pk, product=protected).exists()
    assert public_products().count() == 40
    assert not public_products().filter(selling_enabled=True).exists()
    for department in CURATED:
        listing = client.get(reverse("catalog:department", args=[department]))
        assert listing.context["page"].paginator.count == 5
    for product in public_products():
        detail = client.get(reverse("catalog:detail", args=[product.slug]))
        assert detail.status_code == 200 and "قیمت مرجع بازار ایران" in detail.content.decode()

    call_command("load_awim_demo", confirm_replacement=True, stdout=StringIO(), **opts)
    assert public_products().count() == 40
    assert ProductImage.objects.count() == 41


@pytest.mark.django_db
def test_replacement_rejects_placeholder_and_rolls_back_storage_failure(
    settings, tmp_path, monkeypatch
):
    settings.MEDIA_ROOT = tmp_path / "media"
    manifest, products = manifest_for_test(tmp_path)
    products[0]["iranian_price"].update(observed=1000000, toman=100000)
    manifest.write_text(json.dumps({"products": products}), encoding="utf-8")
    opts = {"replacement_manifest": str(manifest)}
    with pytest.raises(CommandError, match="placeholder"):
        call_command("load_awim_demo", dry_run=True, **opts)
    _, products = manifest_for_test(tmp_path)
    products[0]["gallery"][0]["approved_for_storefront"] = False
    manifest.write_text(json.dumps({"products": products}), encoding="utf-8")
    with pytest.raises(CommandError, match="reuse evidence"):
        call_command("load_awim_demo", dry_run=True, **opts)
    manifest_for_test(tmp_path)
    original_save = ProductImage.save

    def fail(image, *args, **kwargs):
        if image.alt == "تصویر آزمون" and ProductImage.objects.exists():
            raise OSError("test storage failure")
        return original_save(image, *args, **kwargs)

    monkeypatch.setattr(ProductImage, "save", fail)
    with pytest.raises(CommandError, match="rolled back"):
        call_command("load_awim_demo", confirm_replacement=True, **opts)
    assert not Product.objects.exists()
    assert not list(settings.MEDIA_ROOT.rglob("*.webp"))
