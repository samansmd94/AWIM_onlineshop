from io import StringIO

import pytest
from django.contrib import admin
from django.core.management import call_command
from django.urls import reverse

from apps.catalog.admin import ProductForm
from apps.catalog.departments import DEPARTMENTS, FORMER_JEWELRY_ROOT, JEWELRY_ROOT
from apps.catalog.management.commands import reset_awim_catalog
from apps.catalog.models import AdditionalCategory, Category, Product, ProductImage, Variant
from apps.catalog.queries import public_products
from apps.wishlist.models import WishlistItem


@pytest.mark.django_db
def test_reset_preserves_jewelry_parent_and_only_referenced_products(
    client, django_user_model, monkeypatch, settings, tmp_path
):
    settings.MEDIA_ROOT = tmp_path
    settings.SETTINGS_MODULE = "config.settings.testing"
    parent = Category.objects.create(slug=FORMER_JEWELRY_ROOT, name="زیورآلات")
    rings = Category.objects.create(slug="rings", name="انگشتر", parent=parent)
    bangle = Category.objects.create(slug="Bangle", name="النگو", parent=rings)
    shoes = Category.objects.get(slug="awim-bags-shoes")
    assert admin.site.get_model_admin(Category).get_queryset(None).filter(pk=parent.pk).exists()
    assert ProductForm().fields["primary_category"].queryset.filter(pk=parent.pk).exists()
    assert not ProductForm().fields["primary_category"].queryset.filter(pk=rings.pk).exists()

    draft = Product.objects.create(slug="old-draft", title="پیش‌نویس", primary_category=rings)
    retained = Product.objects.create(
        slug="historical",
        title="النگو",
        primary_category=bangle,
        status=Product.Status.PUBLISHED,
        selling_enabled=True,
    )
    variant = Variant.objects.create(product=retained, sku="D11-HISTORICAL", stock=2, price=1000)
    photo = tmp_path / "historical.webp"
    photo.touch()
    ProductImage.objects.create(product=retained, file=photo.name, alt="النگو", cover=True)
    ProductImage.objects.create(product=draft, file=photo.name, alt="انگشتر")
    AdditionalCategory.objects.create(product=retained, category=rings)
    customer = django_user_model.objects.create(mobile="09123456789")
    favorite = WishlistItem.objects.create(customer=customer, product=retained)

    report = StringIO()
    call_command("reset_awim_catalog", dry_run=True, stdout=report)
    assert "delete 1; archive and disable 1" in report.getvalue()
    assert "wishlist.WishlistItem.product: 1" in report.getvalue()
    assert public_products().get() == retained

    real_delete = reset_awim_catalog.delete_catalog_product

    def fail_after_delete(pk):
        real_delete(pk)
        raise RuntimeError("reset interrupted")

    with monkeypatch.context() as patch:
        patch.setattr(reset_awim_catalog, "delete_catalog_product", fail_after_delete)
        with pytest.raises(RuntimeError, match="reset interrupted"):
            call_command("reset_awim_catalog", confirm_reset=True, stdout=StringIO())
    assert Product.objects.filter(pk=draft.pk).exists()
    assert ProductImage.objects.filter(product=draft).exists()

    for _ in range(2):
        call_command("reset_awim_catalog", confirm_reset=True, stdout=StringIO())
        retained.refresh_from_db()
        parent.refresh_from_db()
        assert parent.slug == JEWELRY_ROOT and parent.active and parent.parent_id is None
        assert retained.primary_category_id == parent.pk and not retained.selling_enabled
        assert retained.status == Product.Status.ARCHIVED and retained.variants.get() == variant
        assert WishlistItem.objects.get(pk=favorite.pk).product_id == retained.pk
        assert not AdditionalCategory.objects.filter(product=retained).exists()
        assert Product.objects.count() == 1 and not public_products().exists()
        assert not Category.objects.filter(pk__in=(rings.pk, bangle.pk)).exists()
        assert Category.objects.filter(pk=shoes.pk, active=True).exists()
        assert photo.is_file()
    assert admin.site.get_model_admin(Category).get_queryset(None).filter(pk=parent.pk).exists()
    assert ProductForm().fields["primary_category"].queryset.filter(pk=parent.pk).exists()
    for slug in (FORMER_JEWELRY_ROOT, "rings", "Bangle"):
        assert client.get(reverse("catalog:category", args=[slug])).url == reverse(
            "catalog:department", args=["jewelry"]
        )
    for department in DEPARTMENTS:
        page = client.get(reverse("catalog:department", args=[department.key]))
        assert page.status_code == 200 and page.context["page"].paginator.count == 0
    for route in ("products", "search", "offers"):
        page = client.get(reverse(f"catalog:{route}"), {"q": "النگو"})
        assert page.status_code == 200 and page.context["page"].paginator.count == 0
