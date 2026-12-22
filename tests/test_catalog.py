from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from io import BytesIO, StringIO
from threading import Barrier

import pytest
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import IntegrityError, close_old_connections, connection, transaction
from django.db.models import Count
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from apps.accounts.models import User
from apps.catalog.images import optimized_image
from apps.catalog.models import (
    AdditionalCategory,
    Attribute,
    AttributeValue,
    Category,
    Discount,
    Product,
    ProductImage,
    Variant,
)
from apps.catalog.queries import public_products, public_variant
from apps.catalog.services import (
    adjust_stock,
    display_image,
    effective_price,
    price_range,
    purchasable,
    save_variant,
    set_status,
    stock_status,
)

pytestmark = pytest.mark.django_db


@pytest.fixture
def product():
    category = Category.objects.create(slug="rings", name="انگشتر")
    return Product.objects.create(slug="ring", title="انگشتر يک", primary_category=category)


def cover(product):
    return ProductImage.objects.create(
        product=product, file="catalog/uploads/test.webp", cover=True, alt="انگشتر"
    )


def test_category_integrity(product):
    root = product.primary_category
    child = Category.objects.create(slug="child", name="فرزند", parent=root)
    root.parent = child
    with pytest.raises(ValidationError):
        root.full_clean()
    root.parent = root
    with pytest.raises(ValidationError):
        root.full_clean()
    with pytest.raises(IntegrityError), transaction.atomic():
        Category.objects.create(slug=root.slug, name="تکراری")
    with pytest.raises(ValidationError):
        AdditionalCategory(product=product, category=root).full_clean()
    AdditionalCategory.objects.create(product=product, category=child)
    with pytest.raises(IntegrityError), transaction.atomic():
        child.delete()


def test_publication_visibility_and_archive(product, django_assert_num_queries):
    root = Category.objects.create(slug="root", name="والد")
    category = product.primary_category
    category.parent = root
    category.save()
    product.categories.add(root)
    with pytest.raises(ValidationError):
        set_status(product.pk, Product.Status.PUBLISHED)
    image = cover(product)
    variant = save_variant(Variant(product=product, price=101), [])
    assert not public_products().exists()
    product = set_status(product.pk, Product.Status.PUBLISHED)
    variant.product = product
    assert display_image(product) == image
    with django_assert_num_queries(1):
        assert list(public_products(search="یک", in_stock=False)[:20]) == [product]
    assert list(public_products(category=root, descendants=True)) == [product]
    assert public_variant(variant.sku) == variant
    assert not purchasable(variant)
    root.active = False
    root.save()
    assert not public_products().exists()
    set_status(product.pk, Product.Status.ARCHIVED)
    root.active = True
    root.save()
    assert not public_products().exists()
    assert Variant.objects.filter(pk=variant.pk).exists()


def test_variant_dynamic_values_manual_sku_and_uniqueness(product):
    product.kind = Product.Kind.VARIABLE
    product.save()
    color = Attribute.objects.create(name="رنگ")
    gold = AttributeValue.objects.create(attribute=color, name="طلایی")
    silver = AttributeValue.objects.create(attribute=color, name="نقره‌اي")
    with pytest.raises(ValidationError):
        AttributeValue(attribute=color, name="نقره‌ای").full_clean()
    product.variation_attributes.add(color)
    with pytest.raises(ValidationError):
        save_variant(Variant(product=product, price=100), [])
    variant = save_variant(Variant(product=product, sku=" gj-a۱۲ ", price=101), [gold])
    assert variant.sku == "GJ-A12"
    with pytest.raises(ValidationError):
        save_variant(Variant(product=product, price=100), [gold])
    with pytest.raises(ValidationError):
        save_variant(Variant(product=product, sku="gj-a12", price=100), [silver])
    other = save_variant(Variant(product=product, price=140, stock=7), [silver])
    cover(product)
    set_status(product.pk, Product.Status.PUBLISHED)
    low, high = price_range(product)
    assert (low.effective, high.effective) == (101, 140)
    assert other.stock == 7
    product.title = "ویرایش"
    product.save()
    variant.refresh_from_db()
    assert variant.sku == "GJ-A12"


def test_discount_boundaries_overlap_rounding_and_base_price(product):
    variant = save_variant(Variant(product=product, price=101), [])
    now = timezone.now()
    percent = Discount.objects.create(
        product=product,
        kind=Discount.Kind.PERCENT,
        value=50,
        starts_at=now,
        ends_at=now + timedelta(seconds=1),
    )
    fixed = Discount.objects.create(product=product, kind=Discount.Kind.FIXED, value=60)
    fixed.variants.add(variant)
    assert effective_price(variant, at=now).effective == 41
    assert effective_price(variant, at=now).discount_id == fixed.pk
    cover(product)
    set_status(product.pk, Product.Status.PUBLISHED)
    assert public_products(offers=True, at=now).get() == product
    fixed.active = False
    fixed.save()
    assert effective_price(variant, at=now).effective == 51
    assert effective_price(variant, at=now - timedelta(seconds=1)).effective == 101
    assert effective_price(variant, at=percent.ends_at).effective == 101
    fixed.active = True
    fixed.save()
    variant.price = 40
    save_variant(variant, [])
    assert effective_price(variant, at=percent.ends_at).effective == 40
    assert not public_products(offers=True, at=percent.ends_at).exists()
    with pytest.raises(IntegrityError), transaction.atomic():
        Discount.objects.create(product=product, kind=Discount.Kind.PERCENT, value=100)


def test_stock_validation(product):
    variant = save_variant(Variant(product=product, price=101, low_stock_threshold=2), [])
    assert stock_status(variant) == "out"
    assert stock_status(adjust_stock(variant.pk, delta=2)) == "low"
    assert stock_status(adjust_stock(variant.pk, delta=1)) == "in"
    with pytest.raises(ValidationError):
        adjust_stock(variant.pk, delta=-4)
    assert adjust_stock(variant.pk, quantity=0).stock == 0


@pytest.mark.django_db(transaction=True)
def test_concurrent_sku_and_inventory(product):
    assert connection.vendor == "postgresql"
    category = product.primary_category
    other = Product.objects.create(slug="second", title="دوم", primary_category=category)

    def concurrently(function, arguments):
        barrier = Barrier(2, timeout=5)

        def worker(argument):
            close_old_connections()
            try:
                barrier.wait()
                return function(argument)
            finally:
                connection.close()

        with ThreadPoolExecutor(max_workers=2) as pool:
            return list(pool.map(worker, arguments))

    items = concurrently(
        lambda pk: save_variant(Variant(product_id=pk, price=100), []), [product.pk, other.pk]
    )
    assert items[0].sku != items[1].sku
    pk = items[0].pk
    concurrently(lambda _: adjust_stock(pk, delta=1), [None, None])
    assert Variant.objects.get(pk=pk).stock == 2

    def decrease(_):
        try:
            adjust_stock(pk, delta=-2)
        except ValidationError:
            return False
        return True

    assert sorted(concurrently(decrease, [None, None])) == [False, True]
    assert Variant.objects.get(pk=pk).stock == 0


def png():
    buffer = BytesIO()
    Image.new("RGBA", (30, 20), color=(1, 2, 3, 10)).save(buffer, "PNG")
    return ContentFile(buffer.getvalue(), name="upload.png")


@pytest.mark.django_db(False)
def test_image_validation(settings):
    settings.CATALOG_IMAGE_OUTPUT_EDGE = 12
    with Image.open(optimized_image(png())) as output:
        assert output.format == "WEBP" and output.size == (12, 8)
        assert "A" in output.getbands()
    with pytest.raises(ValidationError):
        optimized_image(ContentFile(b"<html>", name="fake.png"))
    settings.CATALOG_IMAGE_MAX_PIXELS = 100
    with pytest.raises(ValidationError):
        optimized_image(png())
    settings.CATALOG_IMAGE_MAX_BYTES = 10
    with pytest.raises(ValidationError):
        optimized_image(png())


def test_image_constraints_and_variant_fallback(product):
    shared = cover(product)
    sellable = save_variant(Variant(product=product, price=100), [])
    assert display_image(product, sellable) == shared
    image = ProductImage.objects.create(
        product=product, variant=sellable, alt="گونه", file="catalog/uploads/variant.webp"
    )
    assert display_image(product, sellable) == image
    with pytest.raises(IntegrityError), transaction.atomic():
        cover(product)


def test_admin_publication_and_archival(client, product):
    User.objects.create_superuser("09123456789", password="catalog-test-password")
    url = reverse("admin:catalog_product_changelist")
    assert client.get(url).status_code == 302
    assert (
        client.post(
            reverse("admin:login"),
            {
                "username": "09123456789",
                "password": "catalog-test-password",
            },
        ).status_code
        == 302
    )
    response = client.post(url, {"action": "publish", "_selected_action": product.pk}, follow=True)
    assert "برای انتشار لازم است" in response.content.decode()
    cover(product)
    save_variant(Variant(product=product, price=100), [])
    client.post(url, {"action": "publish", "_selected_action": product.pk})
    product.refresh_from_db()
    assert product.status == Product.Status.PUBLISHED
    response = client.post(url, {"action": "archive", "_selected_action": product.pk})
    assert "تأیید بایگانی" in response.content.decode()
    client.post(
        reverse("admin:catalog_product_lifecycle"),
        {"ticket": response.context["ticket"], "confirm": "yes"},
    )
    product.refresh_from_db()
    assert product.status == Product.Status.ARCHIVED


def test_demo_loader_idempotence_and_distribution(settings, tmp_path, product):
    settings.DEBUG = True
    settings.CATALOG_DEMO_ENABLED = True
    settings.MEDIA_ROOT = tmp_path
    product.primary_category.slug = "unrelated"
    product.primary_category.save()
    call_command("load_demo_catalog", dry_run=True)
    assert Product.objects.count() == 1
    call_command("load_demo_catalog")
    demos = Product.objects.filter(demo_key__isnull=False)
    assert demos.count() == 100
    assert demos.filter(kind=Product.Kind.SIMPLE).count() == 69
    assert demos.filter(kind=Product.Kind.VARIABLE).count() == 31
    assert dict(
        demos.values("primary_category__slug")
        .annotate(n=Count("pk"))
        .values_list("primary_category__slug", "n")
    ) == {
        "necklaces": 20,
        "earrings": 20,
        "rings": 15,
        "bracelets": 15,
        "anklets": 10,
        "sets": 10,
        "accessories": 10,
    }
    assert public_products().filter(demo_key__isnull=False).count() == 100
    counts = (
        Variant.objects.count(),
        Attribute.objects.count(),
        AttributeValue.objects.count(),
        ProductImage.objects.count(),
        ProductImage.objects.filter(variant__isnull=False).count(),
        demos.filter(featured=True).count(),
    )
    stock = {status: 0 for status in ("out", "low", "in")}
    for demo in demos.prefetch_related("variants"):
        statuses = {stock_status(item) for item in demo.variants.all() if item.active}
        stock["in" if "in" in statuses else "low" if "low" in statuses else "out"] += 1
    print("DEMO COUNTS:", counts, "discounted:", public_products(offers=True).count(), stock)
    assert all(image.file.storage.exists(image.file.name) for image in ProductImage.objects.all())
    demo = demos.first()
    demo.title = "ویرایش مدیر"
    demo.save()
    output = StringIO()
    call_command("load_demo_catalog", stdout=output)
    assert "Created: 0; existing: 100" in output.getvalue()
    demo.refresh_from_db()
    assert demo.title == "ویرایش مدیر" and Product.objects.count() == 101


@pytest.mark.django_db(False)
def test_demo_loader_production_guard(settings):
    settings.DEBUG = False
    settings.CATALOG_DEMO_ENABLED = True
    with pytest.raises(CommandError):
        call_command("load_demo_catalog")


def test_demo_conflict_is_nonmutating(settings, tmp_path, product):
    settings.DEBUG = settings.CATALOG_DEMO_ENABLED = True
    settings.MEDIA_ROOT = tmp_path
    product.slug = "demo-necklaces-01"
    product.save()
    with pytest.raises(CommandError, match="slug"):
        call_command("load_demo_catalog")
    assert Product.objects.count() == 1
    assert not list(tmp_path.iterdir())


def test_demo_storage_failure_rolls_back(settings, tmp_path, monkeypatch, product):
    settings.DEBUG = settings.CATALOG_DEMO_ENABLED = True
    settings.MEDIA_ROOT = tmp_path
    storage = ProductImage._meta.get_field("file").storage
    save = storage.save
    written = []

    def fail_on_second(*args, **kwargs):
        if written:
            raise OSError("test storage failure")
        written.append(save(*args, **kwargs))
        return written[0]

    monkeypatch.setattr(storage, "save", fail_on_second)
    with pytest.raises(CommandError, match="rolled back"):
        call_command("load_demo_catalog")
    assert Product.objects.count() == 1
    assert not ProductImage.objects.exists()
    assert written and not storage.exists(written[0])


def test_admin_image_replacement_preserves_old_storage(client, settings, tmp_path, product):
    settings.MEDIA_ROOT = tmp_path
    User.objects.create_superuser("09123456789", password="catalog-test-password")
    client.post(
        reverse("admin:login"),
        {
            "username": "09123456789",
            "password": "catalog-test-password",
        },
    )
    data = {"product": product.pk, "alt": "تصویر", "cover": "on", "position": 0, "file": png()}
    response = client.post(reverse("admin:catalog_productimage_add"), data)
    assert response.status_code == 302, getattr(response, "context", None)
    image = ProductImage.objects.get()
    old = image.file.name
    assert old.endswith(".webp") and image.file.storage.exists(old)
    url = reverse("admin:catalog_productimage_change", args=[image.pk])
    data["file"] = ContentFile(b"<html>", name="fake.png")
    assert client.post(url, data).status_code == 200
    image.refresh_from_db()
    assert image.file.name == old
    data["file"] = png()
    assert client.post(url, data).status_code == 302
    image.refresh_from_db()
    assert image.file.name != old and image.file.storage.exists(old)


def test_admin_draft_and_variant_entry(client, product):
    User.objects.create_superuser("09123456789", password="catalog-test-password")
    client.post(
        reverse("admin:login"),
        {
            "username": "09123456789",
            "password": "catalog-test-password",
        },
    )
    response = client.post(
        reverse("admin:catalog_product_add"),
        {
            "title": "گردنبند",
            "slug": "new-draft",
            "kind": Product.Kind.SIMPLE,
            "primary_category": product.primary_category_id,
            "parent_code": "GJ-12",
            **{
                f"{prefix}-{field}_FORMS": 0
                for prefix in ("variants", "images", "discounts")
                for field in ("TOTAL", "INITIAL")
            },
        },
    )
    assert response.status_code == 302
    draft = Product.objects.get(slug="new-draft")
    assert draft.status == Product.Status.DRAFT
    url = reverse("admin:catalog_variant_add")
    submitted = {
        "product": draft.pk,
        "sku": " gj-۱۲ ",
        "price": "120000",
        "active": "on",
        "low_stock_threshold": 3,
        "position": 0,
        "quantity": 2,
    }
    assert client.post(url, submitted).status_code == 302
    assert draft.variants.get(sku="GJ-12").stock == 2
    rejected = client.post(url, {**submitted, "product": product.pk})
    assert rejected.status_code == 200 and "sku" in rejected.context["adminform"].form.errors
    assert (
        client.get(
            reverse("admin:catalog_variant_changelist"),
            {
                "stock_status": "low",
                "q": "GJ-12",
            },
        )
        .context["cl"]
        .result_count
        == 1
    )


@pytest.mark.django_db(False)
def test_image_rejects_non_raster_formats():
    buffer = BytesIO()
    Image.new("RGB", (10, 10)).save(buffer, "GIF")
    with pytest.raises(ValidationError):
        optimized_image(ContentFile(buffer.getvalue(), name="fake.png"))
