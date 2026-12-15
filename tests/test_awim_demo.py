from io import StringIO
from pathlib import Path

import pytest
from django.contrib.staticfiles.finders import find
from django.core.management import call_command
from django.core.management.base import CommandError
from django.urls import reverse

from apps.cart.services import ShoppingError, eligible
from apps.catalog.awim_demo import FAMILIES, SERIES
from apps.catalog.models import Attribute, Category, Product, ProductImage


def run_import(*, legacy=True, **kwargs):
    output = StringIO()
    call_command(
        "load_awim_demo", stdout=output, legacy=legacy, legacy_curated=not legacy, **kwargs
    )
    return output.getvalue()


@pytest.mark.django_db
def test_awim_import_catalog_and_replay(settings, tmp_path, client):
    settings.MEDIA_ROOT = tmp_path
    original = Category.objects.create(slug="rings", name="انگشتر")
    sentinel = tmp_path / "existing.webp"
    sentinel.write_bytes(b"existing media")
    categories_before = set(Category.objects.values_list("slug", flat=True))
    assert "Would create: 160; existing: 0" in run_import(dry_run=True)
    assert set(Category.objects.values_list("slug", flat=True)) == categories_before
    assert Product.objects.count() == Attribute.objects.count() == 0
    assert list(tmp_path.iterdir()) == [sentinel]

    assert "Created: 160; existing: 0" in run_import()
    products = list(
        Product.objects.select_related("primary_category")
        .prefetch_related("variants__values", "images", "specification_set__value")
        .order_by("demo_key")
    )
    assert len(products) == 160
    skus = set()
    for product in products:
        department = product.primary_category.slug.removeprefix("awim-demo-")
        number = int(product.demo_key.rsplit("-", 1)[1])
        family_index, series_index = divmod(number - 1, len(SERIES))
        label, summary, _, specification, variant_label, values, price = FAMILIES[department][
            family_index
        ]
        assert product.title == f"{label} مدل {SERIES[series_index]}"
        assert summary in product.description
        assert product.status == Product.Status.PUBLISHED and not product.selling_enabled
        assert specification in {row.value.name for row in product.specification_set.all()}
        variants = list(product.variants.all())
        variable = bool(variant_label and (series_index + 1) % 2 == 0)
        code = product.demo_key.upper()
        assert product.catalog_sku == code
        assert len(variants) == (2 if variable else 1)
        for offset, variant in enumerate(variants):
            expected = f"{code}-{offset + 1}" if variable else code
            assert variant.sku == expected and expected not in skus
            skus.add(expected)
            assert variant.price == price + (series_index + 1) * 19000 + offset * 45000
            assert variant.stock > 0
            assert [value.name for value in variant.values.all()] == (
                [values[offset]] if variable else []
            )
        images = list(product.images.all())
        assert len(images) == 2 and images[0].cover and not images[1].cover
        assert all(
            image.file.storage.exists(image.file.name) and label in image.alt for image in images
        )
        for image, suffix in zip(images, (".webp", "-detail.webp")):
            asset = f"awim/storefront/demo/{department}-{family_index + 1}{suffix}"
            with image.file.open("rb") as stored:
                assert stored.read() == Path(find(asset)).read_bytes()
    assert len({product.primary_category_id for product in products}) == 8
    assert "Created: 0; existing: 160" in run_import()
    assert ProductImage.objects.count() == 320
    original.refresh_from_db()
    assert original.name == "انگشتر" and sentinel.read_bytes() == b"existing media"
    home = client.get(reverse("home"))
    assert home.status_code == 200
    for item in home.context["departments"]:
        department_url = reverse("catalog:department", args=[item.key])
        assert department_url in home.content.decode()
        assert client.get(department_url).context["page"].paginator.count == 20
    for slug in {product.primary_category.slug for product in products}:
        listing = client.get(reverse("catalog:category", args=[slug]), follow=True)
        assert listing.redirect_chain == [
            (reverse("catalog:department", args=[slug.removeprefix("awim-demo-")]), 301)
        ]
        assert listing.status_code == 200
        assert listing.context["page"].paginator.count == 20
    variant = products[0].variants.all()[0]
    with pytest.raises(ShoppingError, match="قابل خرید نیست"):
        eligible(variant.pk, 1, products[0].pk)


@pytest.mark.django_db
def test_awim_import_rolls_back_files_and_rows(settings, tmp_path, monkeypatch):
    settings.MEDIA_ROOT = tmp_path
    save = ProductImage.save

    def fail_on_second(image, *args, **kwargs):
        if image.position == 1:
            raise OSError("storage failure simulation")
        return save(image, *args, **kwargs)

    categories_before = set(Category.objects.values_list("slug", flat=True))
    monkeypatch.setattr(ProductImage, "save", fail_on_second)
    with pytest.raises(CommandError, match="rolled back"):
        run_import()
    assert Product.objects.count() == Attribute.objects.count() == 0
    assert set(Category.objects.values_list("slug", flat=True)) == categories_before
    assert not list(tmp_path.rglob("*.webp"))

    settings.AWIM_DEMO_IMPORT_ENABLED = False
    with pytest.raises(CommandError, match="development or testing"):
        run_import(dry_run=True)


@pytest.mark.django_db
def test_curated_import_is_noncommercial_and_archives_only_known_demo_rows(
    settings, tmp_path, client, django_user_model
):
    from apps.catalog.awim_curated import CURATED
    from apps.wishlist.models import WishlistItem

    settings.MEDIA_ROOT = tmp_path
    category = Category.objects.create(slug="test-accessories", name="لوازم آزمون")
    old_key = "awim-demo-electronics-01"
    old = Product.objects.create(
        demo_key=old_key,
        slug=old_key,
        title="نمونه پیشین",
        primary_category=category,
        status=Product.Status.PUBLISHED,
    )
    genuine = Product.objects.create(
        slug="genuine-accessory", title="محصول واقعی", primary_category=category
    )
    customer = django_user_model.objects.create(mobile="09123456789")
    wish = WishlistItem.objects.create(customer=customer, product=old)
    assert "Would archive: 1." in run_import(legacy=False, dry_run=True)
    old.refresh_from_db()
    assert old.status == Product.Status.PUBLISHED
    assert Product.objects.count() == 2 and not list(tmp_path.iterdir())

    assert "Created: 40; existing: 0" in run_import(legacy=False)
    products = Product.objects.filter(demo_key__startswith="awim-demo-d7-")
    assert (
        products.count()
        == products.filter(status=Product.Status.PUBLISHED, selling_enabled=False).count()
        == 40
    )
    assert ProductImage.objects.filter(product__in=products, cover=True).count() == 40
    for department, concepts in CURATED.items():
        listing = client.get(reverse("catalog:department", args=[department]))
        assert listing.context["page"].paginator.count == len(concepts) == 5
    for product in products.prefetch_related("images", "variants"):
        assert client.get(reverse("catalog:detail", args=[product.slug])).status_code == 200
        cover = product.images.get(cover=True)
        assert cover.alt and cover.file.storage.exists(cover.file.name)
        assert product.variants.get().stock == 0
    old.refresh_from_db()
    assert old.status == Product.Status.ARCHIVED
    assert WishlistItem.objects.get(pk=wish.pk).product_id == old.pk
    assert Product.objects.get(pk=genuine.pk).demo_key is None
    assert "Created: 0; existing: 40" in run_import(legacy=False)
    assert Product.objects.count() == 42
