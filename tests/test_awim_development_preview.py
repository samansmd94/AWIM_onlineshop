from io import StringIO

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.urls import reverse
from PIL import Image

from apps.cart.services import ShoppingError, eligible
from apps.catalog.departments import DEPARTMENTS, JEWELRY_ROOT
from apps.catalog.models import Category, Product, ProductImage, Variant
from apps.catalog.queries import public_products
from apps.wishlist.models import WishlistItem


@pytest.mark.django_db
def test_actual_development_assortment_replacement(settings, tmp_path, client, django_user_model):
    settings.MEDIA_ROOT = tmp_path / "media"
    manifest = settings.BASE_DIR / "docs/awim/stage-d10-development-catalog.json"
    previous_audit = settings.BASE_DIR / "docs/awim/stage-d9-cleanup-audit.txt"
    disposable = set()
    retained = set()
    for line in previous_audit.read_text().splitlines():
        if line.startswith("Delete "):
            disposable.add(line.removeprefix("Delete "))
        elif line.startswith("Archive/retain "):
            retained.add(line.removeprefix("Archive/retain ").split(":", 1)[0])
    rings = Category.objects.create(slug="rings", name="انگشتر")
    Category.objects.create(slug="earrings", name="گوشواره")
    bangle_category = Category.objects.create(slug="Bangle", name="النگو", parent=rings)
    Product.objects.bulk_create(
        Product(
            slug=key,
            demo_key=key,
            title=key,
            primary_category=rings,
            status=Product.Status.PUBLISHED,
        )
        for key in sorted(disposable | retained)
    )
    bangle = Product.objects.create(
        slug="BangleBright",
        title="النگو",
        primary_category=bangle_category,
        status=Product.Status.PUBLISHED,
    )
    draft = Product.objects.create(slug="BangleShell", title="پیش‌نویس", primary_category=rings)
    Variant.objects.create(product=bangle, sku="BANGLE-BRIGHT", price=10000)
    shared = settings.MEDIA_ROOT / "historical.webp"
    shared.parent.mkdir()
    Image.new("RGB", (20, 20)).save(shared)
    for product in (bangle, draft):
        ProductImage.objects.create(product=product, file=shared.name, alt="النگو", cover=True)
    customer = django_user_model.objects.create(mobile="09123456789")
    WishlistItem.objects.bulk_create(
        WishlistItem(customer=customer, product=product)
        for product in Product.objects.filter(demo_key__in=retained)
    )
    out = StringIO()
    call_command("load_awim_demo", inspect_cleanup=True, stdout=out)
    audit = tmp_path / "approved.txt"
    audit.write_text(out.getvalue(), encoding="utf-8")
    args = {
        "replacement_manifest": str(manifest),
        "development_preview": True,
        "cleanup_audit": audit,
    }
    with pytest.raises(CommandError, match="development-preview mode"):
        call_command("load_awim_demo", replacement_manifest=str(manifest), dry_run=True)
    expected = Product.objects.count()
    audit.write_text(out.getvalue().replace("Delete demo-sets-01\n", ""), encoding="utf-8")
    with pytest.raises(CommandError, match="differs"):
        call_command("load_awim_demo", confirm_replacement=True, stdout=StringIO(), **args)
    assert Product.objects.count() == expected
    audit.write_text(out.getvalue(), encoding="utf-8")
    preview = StringIO()
    call_command("load_awim_demo", dry_run=True, stdout=preview, **args)
    assert "Would create: 40; existing: 0" in preview.getvalue()
    assert Product.objects.count() == expected
    assert list(settings.MEDIA_ROOT.iterdir()) == [shared]
    call_command("load_awim_demo", confirm_replacement=True, stdout=StringIO(), **args)
    assert Product.objects.count() == 48
    assert Product.objects.filter(status=Product.Status.ARCHIVED).count() == 7
    assert Product.objects.filter(status=Product.Status.DRAFT).get() == draft
    assert public_products().count() == 40
    assert not public_products().filter(selling_enabled=True).exists()
    assert WishlistItem.objects.filter(product__status=Product.Status.ARCHIVED).count() == 6
    assert shared.is_file() and ProductImage.objects.filter(file=shared.name).count() == 2
    rings.refresh_from_db()
    bangle_category.refresh_from_db()
    assert not rings.active and not bangle_category.active
    assert public_products().filter(primary_category__slug=JEWELRY_ROOT).count() == 5
    assert not Category.objects.filter(slug="earrings").exists()
    from django.contrib import admin

    managed_categories = admin.site.get_model_admin(Category).get_queryset(None)
    assert not managed_categories.filter(slug__in=("rings", "Bangle", "earrings")).exists()
    assert managed_categories.filter(slug=JEWELRY_ROOT).exists()
    for slug in ("rings", "Bangle", "earrings"):
        assert client.get(reverse("catalog:category", args=[slug])).url == reverse(
            "catalog:department", args=["jewelry"]
        )
    for department in DEPARTMENTS:
        page = client.get(reverse("catalog:department", args=[department.key]))
        assert page.status_code == 200 and page.context["page"].paginator.count == 5
        if department.key == "jewelry":
            assert "بخش‌های زیورآلات" not in page.content.decode()
    for product in public_products():
        detail = client.get(reverse("catalog:detail", args=[product.slug]))
        assert detail.status_code == 200
        assert "تصویر نمایشی" in detail.content.decode()
        cover = product.images.get(cover=True)
        assert cover.file.url in detail.content.decode()
        with cover.file.open("rb") as photo, Image.open(photo) as image:
            assert image.format == "WEBP" and image.size == (560, 560)
            image.verify()
        if not product.variants.exists():
            assert "قیمت در انتظار تأیید" in detail.content.decode()
    assert client.get(reverse("catalog:search"), {"q": "WH-CH520"}).context["page"].paginator.count
    variant = Variant.objects.filter(product__in=public_products()).first()
    with pytest.raises(ShoppingError):
        eligible(variant.pk, 1)
    call_command("load_awim_demo", confirm_replacement=True, stdout=StringIO(), **args)
    assert Product.objects.count() == 48
    settings.AWIM_DEMO_IMPORT_ENABLED = False
    assert public_products().count() == 0
