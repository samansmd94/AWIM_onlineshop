import json
from io import StringIO

import pytest
from django.contrib.admin.models import DELETION, LogEntry
from django.core.management import call_command
from django.core.management.base import CommandError
from django.urls import reverse
from django.utils import timezone

from apps.catalog.admin import ProductForm
from apps.catalog.departments import DEPARTMENTS
from apps.catalog.models import Category, Product, ProductImage, Variant
from apps.catalog.queries import public_products
from apps.orders.models import Order, OrderItem


@pytest.mark.django_db
def test_flat_market_reuses_existing_roots_and_preserves_history(settings, tmp_path, client):
    settings.MEDIA_ROOT = tmp_path / "media"
    jewelry = Category.objects.create(slug="awim-jewelry", name="زیورآلات")
    child = Category.objects.get(slug="awim-home-appliances")
    root_id = child.parent_id
    Product.objects.bulk_create(
        Product(
            slug=f"historical-{index}",
            title=f"Historical {index}",
            primary_category=child,
            status=Product.Status.ARCHIVED,
            selling_enabled=False,
        )
        for index in range(7)
    )
    source = settings.BASE_DIR / "docs/awim/stage-d12-1-development-catalog.json"
    document = json.loads(source.read_text())
    manifest = tmp_path / "fixture.json"
    opts = {
        "replacement_manifest": str(manifest),
        "development_preview": True,
        "flat_market": True,
        "stdout": StringIO(),
    }
    manifest.write_text(json.dumps({**document, "products": document["products"][:-1]}))
    with pytest.raises(CommandError, match="forty"):
        call_command("load_awim_demo", confirm_replacement=True, **opts)
    assert Category.objects.filter(pk=child.pk).exists()

    manifest.write_text(json.dumps(document))
    call_command("load_awim_demo", dry_run=True, **opts)
    assert Product.objects.count() == 7 and Category.objects.filter(pk=child.pk).exists()
    for _ in range(2):
        call_command("load_awim_demo", confirm_replacement=True, **opts)
        assert Category.objects.count() == 8
        assert not Category.objects.exclude(parent=None, active=True).exists()
        assert ProductForm().fields["primary_category"].queryset.count() == 8
        assert Category.objects.get(slug="awim-jewelry").pk == jewelry.pk
        assert (
            Product.objects.filter(status=Product.Status.ARCHIVED, primary_category=root_id).count()
            == 7
        )
        assert Product.objects.count() == 47
        assert public_products().count() == 40
        assert not public_products(available=True).exists()
        for department in DEPARTMENTS:
            response = client.get(reverse("catalog:department", args=[department.key]))
            assert response.context["page"].paginator.count == 5
    assert client.get(reverse("catalog:category", args=[child.slug])).url == reverse(
        "catalog:department", args=["home"]
    )
    for cover in ProductImage.objects.filter(cover=True):
        assert cover.file.storage.exists(cover.file.name)


@pytest.mark.django_db
def test_bulk_confirmed_delete_and_explicit_protected_archive(client, django_user_model):
    staff = django_user_model.objects.create_superuser("09123456789", password="fixture-password")
    assert (
        client.post(
            reverse("admin:login"), {"username": staff.mobile, "password": "fixture-password"}
        ).status_code
        == 302
    )
    category = Category.objects.get(slug="awim-home")
    disposable = Product.objects.create(
        slug="disposable", title="حذف‌شدنی", primary_category=category
    )
    protected = Product.objects.create(
        slug="protected",
        title="محافظت‌شده",
        primary_category=category,
        selling_enabled=True,
    )
    variant = Variant.objects.create(product=protected, sku="PROTECTED", price=100)
    order = Order.objects.create(
        customer=staff,
        customer_snapshot={},
        address_snapshot={},
        shipping_snapshot={},
        subtotal=100,
        discount=0,
        shipping_fee=0,
        total=100,
        expires_at=timezone.now(),
    )
    OrderItem.objects.create(
        order=order,
        variant=variant,
        snapshot={
            "variant": variant.pk,
            "product": protected.pk,
            "title": protected.title,
            "sku": variant.sku,
        },
        quantity=1,
        original=100,
        effective=100,
        subtotal=100,
    )
    url = reverse("admin:catalog_product_changelist")
    params = {
        "action": "delete_selected_products",
        "_selected_action": [disposable.pk, protected.pk],
    }
    confirmation = client.post(url, params)
    assert (
        len(confirmation.context["eligible"])
        == len(confirmation.context["protected_products"])
        == 1
    )
    assert Product.objects.count() == 2
    assert client.post(url, {**params, "confirm_delete": "yes"}).status_code == 200
    assert Product.objects.count() == 2
    assert (
        client.post(
            url,
            {
                **params,
                "confirm_delete": "yes",
                "deletion_plan": confirmation.context["deletion_plan"],
            },
        ).status_code
        == 302
    )
    assert LogEntry.objects.filter(object_id=str(disposable.pk), action_flag=DELETION).exists()
    assert not Product.objects.filter(pk=disposable.pk).exists()
    archive_url = reverse("admin:catalog_product_delete", args=[protected.pk])
    assert "بایگانی محصول" in client.get(archive_url).content.decode()
    assert client.post(archive_url, {"confirm_archive": "yes"}).status_code == 302
    protected.refresh_from_db()
    assert protected.status == Product.Status.ARCHIVED and not protected.selling_enabled
    confirmation = client.get(archive_url)
    change_url = reverse("admin:catalog_product_change", args=[protected.pk])
    assert change_url in confirmation.content.decode() and "انصراف" in confirmation.content.decode()
    assert client.get(change_url).status_code == 200
    assert not client.get(change_url).context["has_change_permission"]
    assert order.items.get().variant_id == variant.pk
