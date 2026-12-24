from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from threading import Barrier

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import close_old_connections, connection
from django.db.migrations.executor import MigrationExecutor
from django.urls import reverse
from PIL import Image

from apps.accounts.models import User
from apps.catalog.models import Attribute, AttributeValue, Category, Product, ProductImage, Variant
from apps.catalog.queries import public_products
from apps.catalog.services import assign_parent_sku, purchasable, save_variant

pytestmark = pytest.mark.django_db


@pytest.fixture
def staff(client):
    User.objects.create_superuser("09123456789", password="catalog-test-password")
    client.post(
        reverse("admin:login"),
        {
            "username": "09123456789",
            "password": "catalog-test-password",
        },
    )
    return client


def management(variants=(0, 0), images=(0, 0), discounts=(0, 0)):
    result = {}
    for prefix, (total, initial) in (
        ("variants", variants),
        ("images", images),
        ("discounts", discounts),
    ):
        result[f"{prefix}-TOTAL_FORMS"] = total
        result[f"{prefix}-INITIAL_FORMS"] = initial
    return result


def upload():
    data = BytesIO()
    Image.new("RGB", (50, 30)).save(data, "PNG")
    return SimpleUploadedFile("test.png", data.getvalue(), content_type="image/png")


def debug(response):
    context = response.context
    form = context.get("adminform") if context else None
    return context.get("errors") if context else None, form.form.errors if form else None


def test_simple_create_publish_sale_toggle_and_cover(staff, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    category = Category.objects.create(slug="rings", name="انگشتر")
    add = reverse("admin:catalog_product_add")
    assert staff.get(add).status_code == 200
    data = {
        **management(images=(1, 0), discounts=(1, 0)),
        "title": "انگشتر",
        "slug": "one",
        "kind": "simple",
        "primary_category": category.pk,
        "publication": "published",
        "selling_enabled": "on",
        "parent_code": " gj-۱۲ ",
        "simple_price": 100001,
        "simple_stock": 4,
        "simple_threshold": 2,
        "images-0-file": upload(),
        "images-0-alt": "تصویر",
        "images-0-cover": "on",
        "images-0-position": 0,
        "discounts-0-kind": "percent",
        "discounts-0-value": 50,
        "discounts-0-active": "on",
    }
    reply = staff.post(add, data)
    assert reply.status_code == 302, debug(reply)
    product = Product.objects.get()
    variant = product.variants.get()
    image = product.images.get()
    assert product.catalog_sku == variant.sku == "GJ-12"
    assert product.reserved_sku is None and (variant.price, variant.stock) == (100001, 4)
    assert purchasable(variant)
    assert image.file.name.endswith(".webp")
    url = reverse("admin:catalog_product_change", args=[product.pk])
    html = staff.get(url).content.decode()
    assert '<del class="catalog-original">۱۰۰,۰۰۱</del>' in html
    assert 'class="catalog-effective">۵۰,۰۰۱' in html
    discount = product.discounts.get()
    data.update(
        {
            **management(images=(1, 1), discounts=(1, 1)),
            "images-0-id": image.pk,
            "discounts-0-id": discount.pk,
            "images-0-file": "",
            "images-0-DELETE": "on",
            "images-0-confirm_remove": "on",
        }
    )
    data.pop("selling_enabled")
    assert staff.post(url, data).status_code == 200
    product.refresh_from_db()
    assert product.selling_enabled and ProductImage.objects.filter(pk=image.pk).exists()
    data.pop("images-0-DELETE")
    response = staff.post(url, data)
    assert response.status_code == 302, debug(response)
    variant.refresh_from_db()
    assert public_products().filter(pk=product.pk).exists() and not purchasable(variant)
    data["publication"] = "draft"
    assert staff.post(url, data).status_code == 302
    assert not public_products().filter(pk=product.pk).exists()


def test_inline_variations_and_invalid_combinations(staff):
    category = Category.objects.create(slug="rings", name="انگشتر")
    attribute = Attribute.objects.create(name="رنگ")
    gold = AttributeValue.objects.create(attribute=attribute, name="طلایی")
    silver = AttributeValue.objects.create(attribute=attribute, name="نقره‌ای")
    size = Attribute.objects.create(name="سایز")
    wrong = AttributeValue.objects.create(attribute=size, name="۱")
    data = {
        **management(variants=(2, 0)),
        "title": "انگشتر",
        "slug": "var",
        "kind": "variable",
        "primary_category": category.pk,
        "publication": "draft",
        "options": [attribute.pk],
        "variants-0-selected_values": [gold.pk],
        "variants-1-selected_values": [silver.pk],
    }
    for index in range(2):
        data.update(
            {
                f"variants-{index}-price": 100 + index,
                f"variants-{index}-quantity": index,
                f"variants-{index}-active": "on",
                f"variants-{index}-position": index,
                f"variants-{index}-low_stock_threshold": 1,
            }
        )
    url = reverse("admin:catalog_product_add")
    assert staff.post(url, {**data, "variants-1-selected_values": [gold.pk]}).status_code == 200
    assert staff.post(url, {**data, "variants-1-selected_values": [wrong.pk]}).status_code == 200
    assert not Product.objects.exists()
    reply = staff.post(url, data)
    assert reply.status_code == 302, debug(reply)
    product = Product.objects.get()
    assert len({product.catalog_sku, *product.variants.values_list("sku", flat=True)}) == 3
    assert list(product.variants.values_list("price", "stock")) == [(100, 0), (101, 1)]


def test_admin_rejects_self_parent_and_cycles(staff):
    parent = Category.objects.create(slug="p", name="والد")
    child = Category.objects.create(slug="c", name="فرزند", parent=parent)
    url = reverse("admin:catalog_category_change", args=[parent.pk])
    for pk in (parent.pk, child.pk):
        response = staff.post(
            url,
            {
                "name": parent.name,
                "slug": parent.slug,
                "parent": pk,
                "position": 0,
                "active": "on",
            },
        )
        assert response.status_code == 200
        assert "چرخه" in response.context["adminform"].form.errors["parent"][0]
    parent.refresh_from_db()
    assert parent.parent_id is None


@pytest.mark.django_db(transaction=True)
def test_parent_and_variant_sku_concurrency():
    category = Category.objects.create(slug="r", name="انگشتر")
    products = [
        Product.objects.create(slug=str(index), primary_category=category) for index in range(2)
    ]
    barrier = Barrier(2, timeout=5)

    def allocate(index):
        close_old_connections()
        try:
            barrier.wait()
            product = products[index]
            if index:
                return save_variant(Variant(product=product, price=100), []).sku
            return assign_parent_sku(product)
        finally:
            connection.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        codes = list(pool.map(allocate, range(2)))
    assert len(set(codes)) == 2 and all(code.startswith("AWIM-") for code in codes)


@pytest.mark.django_db(transaction=True)
def test_catalog_migration_preserves_existing_records():
    prior = [("catalog", "0001_initial")]
    target = [("catalog", "0002_product_selling_and_sku")]
    executor = MigrationExecutor(connection)
    executor.migrate(prior)
    try:
        apps = executor.loader.project_state(prior).apps
        category = apps.get_model("catalog", "Category").objects.create(slug="test", name="دسته")
        product = apps.get_model("catalog", "Product").objects.create(
            slug="legacy", primary_category=category, kind="simple"
        )
        other = apps.get_model("catalog", "Product").objects.create(
            slug="legacy-var", primary_category=category, kind="variable"
        )
        variant = apps.get_model("catalog", "Variant").objects.create(
            product=product, sku="GJ-000101", price=123, stock=4
        )
        apps.get_model("catalog", "ProductImage").objects.create(
            product=product, file="catalog/uploads/legacy.webp", cover=True
        )
        MigrationExecutor(connection).migrate(target)
        historical = (
            MigrationExecutor(connection)
            .loader.project_state(target)
            .apps.get_model("catalog", "Product")
        )
        current = historical.objects.get(pk=product.pk)
        assert current.reserved_sku is None
        assert current.variants.get().sku == variant.sku
        assert current.selling_enabled
        assert current.variants.values_list("price", "stock").get() == (123, 4)
        assert current.images.get().file.name == "catalog/uploads/legacy.webp"
        assert historical.objects.get(pk=other.pk).reserved_sku == "GJ-000102"
    finally:
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())


def test_cover_replacement_and_foreign_variant_rejection(staff, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    category = Category.objects.create(slug="c", name="دسته")
    product = Product.objects.create(slug="p", title="محصول", primary_category=category)
    other = Product.objects.create(slug="other", title="دیگر", primary_category=category)
    own = save_variant(Variant(product=product, price=100), [])
    foreign = save_variant(Variant(product=other, price=100), [])
    cover = ProductImage.objects.create(
        product=product, file=upload(), cover=True, alt="قبلی", position=9
    )
    old_file = cover.file.name
    from apps.catalog.services import set_status

    set_status(product.pk, Product.Status.PUBLISHED)
    url = reverse("admin:catalog_product_change", args=[product.pk])
    data = {
        **management(images=(3, 1)),
        "title": product.title,
        "slug": product.slug,
        "kind": "simple",
        "primary_category": category.pk,
        "publication": "published",
        "selling_enabled": "on",
        "images-0-id": cover.pk,
        "images-0-alt": "قبلی",
        "images-0-cover": "on",
        "images-0-position": 9,
        "images-0-DELETE": "on",
        "images-1-alt": "جدید",
        "images-1-cover": "on",
        "images-1-position": 10,
        "images-2-alt": "گونه",
        "images-2-position": 1,
    }

    def submit(**overrides):
        return staff.post(
            url,
            {
                **data,
                "images-1-file": upload(),
                "images-2-file": upload(),
                **overrides,
            },
        )

    assert submit(**{"images-2-variant": own.pk}).status_code == 200
    data["images-0-confirm_remove"] = "on"
    assert submit(**{"images-2-variant": foreign.pk}).status_code == 200
    reply = submit(**{"images-2-variant": own.pk})
    assert reply.status_code == 302, debug(reply)
    assert list(product.images.values_list("cover", "position")) == [(False, 1), (True, 10)]
    assert cover.file.storage.exists(old_file)


def test_archive_requires_confirmation_and_preserves_sku(staff):
    category = Category.objects.create(slug="c", name="دسته")
    product = Product.objects.create(slug="p", title="محصول", primary_category=category)
    variant = save_variant(Variant(product=product, price=100), [])
    url = reverse("admin:catalog_product_change", args=[product.pk])
    data = {
        **management(),
        "title": product.title,
        "slug": product.slug,
        "kind": "simple",
        "primary_category": category.pk,
        "publication": "archived",
    }
    assert staff.post(url, data).status_code == 200
    product.refresh_from_db()
    assert product.status == Product.Status.DRAFT
    assert staff.post(url, {**data, "confirm_archive": "on"}).status_code == 302
    product.refresh_from_db()
    assert product.status == Product.Status.ARCHIVED and product.catalog_sku == variant.sku
    from django.contrib.admin.models import LogEntry

    entry = LogEntry.objects.get(object_id=str(product.pk))
    assert "فرم محصول" in entry.get_change_message()
    assert "پیش‌نویس" in entry.get_change_message()


def test_catalog_navigation_and_storefront_permission_boundary(staff):
    response = staff.get(reverse("admin:index"))
    catalog = next(a for a in response.context["app_list"] if a["app_label"] == "catalog")
    assert {item["object_name"] for item in catalog["models"]} == {
        "DepartmentPresentation",
        "CommercialChange",
        "Product",
        "Attribute",
        "Category",
    }
    from django.contrib.auth import BACKEND_SESSION_KEY, HASH_SESSION_KEY, SESSION_KEY
    from django.test import Client
    from django.utils import timezone

    from apps.accounts.session import CUSTOMER_BACKEND, SESSION_CONTEXT

    user = User.objects.get()
    user.mobile_verified_at = timezone.now()
    user.save(update_fields=["mobile_verified_at"])
    customer = Client()
    session = customer.session
    session.update(
        {
            SESSION_KEY: str(user.pk),
            BACKEND_SESSION_KEY: CUSTOMER_BACKEND,
            HASH_SESSION_KEY: user.get_session_auth_hash(),
            SESSION_CONTEXT: "customer",
        }
    )
    session.save()
    assert customer.get(reverse("admin:catalog_product_add")).status_code == 302
    assert staff.get(reverse("admin:catalog_product_add")).status_code == 200


def test_integrated_discount_targets_validate_and_apply(staff):
    from apps.catalog.models import Discount
    from apps.catalog.services import effective_price

    category = Category.objects.create(slug="c", name="دسته")
    product = Product.objects.create(
        slug="p", title="محصول", primary_category=category, kind=Product.Kind.VARIABLE
    )
    attribute = Attribute.objects.create(name="ویژگی")
    product.variation_attributes.add(attribute)
    values = [
        AttributeValue.objects.create(attribute=attribute, name=name) for name in ("یک", "دو")
    ]
    first, second = [
        save_variant(Variant(product=product, price=price), [value])
        for price, value in zip([100, 120], values, strict=True)
    ]
    url = reverse("admin:catalog_product_change", args=[product.pk])
    data = {
        **management(discounts=(2, 0)),
        "title": product.title,
        "slug": product.slug,
        "kind": "variable",
        "primary_category": category.pk,
        "publication": "draft",
        "discounts-0-kind": "percent",
        "discounts-0-value": 20,
        "discounts-0-active": "on",
        "discounts-1-kind": "fixed",
        "discounts-1-value": 30,
        "discounts-1-active": "on",
        "discounts-1-variants": [second.pk],
    }
    assert staff.post(url, {**data, "discounts-1-value": 120}).status_code == 200
    assert not Discount.objects.exists()
    assert staff.post(url, data).status_code == 302
    assert effective_price(first).effective == 70
    assert effective_price(second).effective == 90
    targeted = product.discounts.get(kind="fixed")
    targeted.variants.add(second)
    data.update(management(discounts=(2, 2)))
    data["discounts-0-id"] = product.discounts.get(kind="percent").pk
    data["discounts-1-id"] = targeted.pk
    assert staff.post(url, data).status_code == 302
    assert list(targeted.variants.all()) == [second]
    assert effective_price(first).effective == 80
    assert effective_price(second).effective == 90


def test_gallery_upload_without_cover_reproduced_and_fixed(staff, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    category = Category.objects.create(slug="new", name="دسته")
    add = reverse("admin:catalog_product_add")
    base = {
        **management(images=(1, 0)),
        "title": "محصول تازه",
        "slug": "new-product",
        "primary_category": category.pk,
        "publication": "published",
        "selling_enabled": "on",
        "simple_price": 200,
        "simple_stock": 0,
        "simple_threshold": 2,
        "images-0-alt": "تصویر",
        "images-0-position": 0,
    }
    response = staff.post(add, {**base, **management()})
    assert response.status_code == 200
    assert "تصویر اصلی برای انتشار لازم است" in response.content.decode()
    assert response.context["adminform"].form["title"].value() == base["title"]
    assert not Product.objects.exists()
    reply = staff.post(add, {**base, "images-0-file": upload()})
    assert reply.status_code == 302, debug(reply)
    product = Product.objects.get()
    image = product.images.get()
    assert image.cover and image.file.storage.exists(image.file.name)
    assert product.kind == Product.Kind.SIMPLE and product.status == Product.Status.PUBLISHED
    assert public_products(available=False).get() == product
    assert not public_products(available=True).exists()
    html = staff.get(reverse("admin:catalog_product_changelist")).content.decode()
    assert image.file.url in html and "ناموجود" in html


def test_infer_variable_publish_single_combination(staff, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    category = Category.objects.create(slug="rings", name="انگشتر")
    attribute = Attribute.objects.create(name="رنگ")
    value = AttributeValue.objects.create(attribute=attribute, name="طلایی")
    data = {
        **management(variants=(1, 0), images=(1, 0)),
        "title": "انگشتر",
        "slug": "variable-one",
        "primary_category": category.pk,
        "publication": "published",
        "selling_enabled": "on",
        "options": [attribute.pk],
        "variants-0-selected_values": [value.pk],
        "variants-0-price": 100,
        "variants-0-active": "on",
        "variants-0-position": 0,
        "variants-0-low_stock_threshold": 1,
        "variants-0-quantity": 3,
        "images-0-file": upload(),
        "images-0-alt": "تصویر",
        "images-0-position": 0,
    }
    response = staff.post(reverse("admin:catalog_product_add"), data)
    assert response.status_code == 302, debug(response)
    product = Product.objects.get()
    assert product.kind == Product.Kind.VARIABLE and product.status == Product.Status.PUBLISHED
    assert product.variants.count() == 1 and product.images.get().cover
    assert product.catalog_sku != product.variants.get().sku


def test_single_category_and_hidden_fields_preserve_legacy(staff):
    primary = Category.objects.create(slug="a", name="الف")
    legacy = Category.objects.create(slug="b", name="ب")
    product = Product.objects.create(
        title="نمونه", slug="sample", primary_category=primary, featured=True
    )
    product.categories.add(legacy)
    url = reverse("admin:catalog_product_change", args=[product.pk])
    form = staff.get(url).context["adminform"].form
    assert not {"kind", "featured", "extra_categories"}.intersection(form.fields)
    assert form.fields["primary_category"].label == "دسته‌بندی"
    data = {
        **management(),
        "title": product.title,
        "slug": product.slug,
        "primary_category": primary.pk,
        "publication": "draft",
        "featured": "",
        "extra_categories": [primary.pk],
        "kind": "variable",
    }
    assert staff.post(url, data).status_code == 302
    product.refresh_from_db()
    assert product.featured and product.kind == Product.Kind.SIMPLE
    assert list(product.categories.all()) == [legacy]


def test_draft_type_transition_without_variants(staff):
    category = Category.objects.create(slug="cat", name="دسته")
    attribute = Attribute.objects.create(name="رنگ")
    product = Product.objects.create(slug="draft", title="نمونه", primary_category=category)
    url = reverse("admin:catalog_product_change", args=[product.pk])
    data = {
        **management(),
        "title": product.title,
        "slug": product.slug,
        "primary_category": category.pk,
        "publication": "draft",
    }
    assert staff.post(url, {**data, "options": [attribute.pk]}).status_code == 302
    product.refresh_from_db()
    code = product.catalog_sku
    assert product.kind == Product.Kind.SIMPLE
    assert staff.post(url, data).status_code == 302
    product.refresh_from_db()
    assert product.kind == Product.Kind.SIMPLE and product.catalog_sku == code
    assert staff.post(url, {**data, "simple_price": 100, "simple_stock": 8}).status_code == 302
    variant = product.variants.get()
    value = AttributeValue.objects.create(attribute=attribute, name="طلایی")
    assert (
        staff.post(
            url,
            {
                **data,
                **management(variants=(1, 0)),
                "variants-0-selected_values": [value.pk],
                "variants-0-price": 100,
                "variants-0-low_stock_threshold": 1,
                "variants-0-active": "on",
                "variants-0-position": 0,
            },
        ).status_code
        == 200
    )
    product.refresh_from_db()
    assert product.kind == Product.Kind.SIMPLE and product.variants.get().sku == variant.sku


def test_product_admin_empty_image_discount_forms_and_menu(staff):
    response = staff.get(reverse("admin:catalog_product_add"))
    assert response.status_code == 200
    html = response.content.decode()
    assert 'data-inline-type="stacked"' in html
    assert 'id="images-group"' in html and 'id="discounts-group"' in html
    assert 'name="images-TOTAL_FORMS" value="0"' in html
    assert 'name="discounts-TOTAL_FORMS" value="0"' in html
    assert "data-attribute" not in html  # no values configured in this test
    menu = staff.get(reverse("admin:index")).context["app_list"]
    catalog = next(app for app in menu if app["app_label"] == "catalog")
    assert {model["name"] for model in catalog["models"]} == {
        "تنظیمات نمایش بخش‌ها",
        "تاریخچه موجودی و قیمت",
        "محصولات",
        "دسته‌بندی‌ها",
        "ویژگی‌ها",
    }


def test_legacy_additional_category_excluded_from_public_selector(staff, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    primary = Category.objects.create(slug="primary", name="دسته اصلی")
    legacy = Category.objects.create(slug="legacy", name="دسته قبلی")
    product = Product.objects.create(slug="sample", title="نمونه", primary_category=primary)
    product.categories.add(legacy)
    save_variant(Variant(product=product, price=100), [])
    ProductImage.objects.create(product=product, file=upload(), cover=True, alt="تصویر")
    from apps.catalog.services import set_status

    set_status(product.pk, Product.Status.PUBLISHED)
    assert public_products(category=primary).get() == product
    assert not public_products(category=legacy).exists()
    assert product.categories.filter(pk=legacy.pk).exists()


def test_edit_simple_sku_and_conflict(staff):
    from apps.catalog.models import Specification

    category = Category.objects.create(slug="a", name="الف")
    other = Category.objects.create(slug="b", name="ب")
    product = Product.objects.create(title="نمونه", slug="sample", primary_category=category)
    variant = save_variant(Variant(product=product, price=100), [])
    foreign = Product.objects.create(title="دیگر", slug="other", primary_category=category)
    code = assign_parent_sku(foreign)
    attr = Attribute.objects.create(name="جنس")
    value = AttributeValue.objects.create(attribute=attr, name="نقره")
    Specification.objects.create(product=product, value=value)
    url = reverse("admin:catalog_product_change", args=[product.pk])
    form = staff.get(url).context["adminform"].form
    assert not form.fields["parent_code"].disabled
    assert not {"options", "specifications"}.intersection(form.fields)
    data = {
        **management(),
        "title": product.title,
        "slug": product.slug,
        "primary_category": other.pk,
        "publication": "draft",
        "parent_code": code,
    }
    assert staff.post(url, data).status_code == 200
    variant.refresh_from_db()
    assert variant.sku != code
    data["parent_code"] = " gj-۱۲۳ "
    assert staff.post(url, data).status_code == 302
    variant.refresh_from_db()
    product.refresh_from_db()
    assert variant.sku == product.catalog_sku == "GJ-123"
    assert variant.price == 100 and product.primary_category == other
    assert Specification.objects.filter(product=product, value=value).exists()
    data["parent_code"] = ""
    assert staff.post(url, data).status_code == 302
    variant.refresh_from_db()
    assert variant.sku == "GJ-123"


@pytest.mark.django_db(transaction=True)
def test_concurrent_parent_sku_edits():
    from django.core.exceptions import ValidationError

    category = Category.objects.create(slug="a", name="الف")
    products = [
        Product.objects.create(title=str(i), slug=str(i), primary_category=category)
        for i in range(2)
    ]
    for product in products:
        assign_parent_sku(product)
    barrier = Barrier(2, timeout=5)

    def edit(product):
        close_old_connections()
        try:
            barrier.wait()
            return assign_parent_sku(product, "GJ-MANUAL")
        except ValidationError:
            return None
        finally:
            connection.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(edit, products))
    assert results.count("GJ-MANUAL") == 1
    assert Product.objects.filter(reserved_sku="GJ-MANUAL").count() == 1


def test_existing_variable_ordinary_edit_with_omitted_disabled_values(staff):
    category = Category.objects.create(slug="ordinary", name="دسته")
    attribute = Attribute.objects.create(name="رنگ")
    value = AttributeValue.objects.create(attribute=attribute, name="طلایی")
    product = Product.objects.create(
        title="قبل", slug="ordinary", primary_category=category, kind=Product.Kind.VARIABLE
    )
    product.variation_attributes.add(attribute)
    variant = save_variant(Variant(product=product, price=100, stock=7), [value])
    response = staff.post(
        reverse("admin:catalog_product_change", args=[product.pk]),
        {
            **management(variants=(1, 1)),
            "title": "بعد",
            "slug": product.slug,
            "primary_category": category.pk,
            "publication": "draft",
            "variants-0-id": variant.pk,
            "variants-0-price": 100,
            "variants-0-low_stock_threshold": 0,
            "variants-0-active": "on",
            "variants-0-position": 0,
        },
    )
    assert response.status_code == 302, debug(response)
    product.refresh_from_db()
    variant.refresh_from_db()
    assert product.title == "بعد" and variant.stock == 7


@pytest.mark.parametrize("variable", [False, True])
def test_complete_product_deletion(staff, settings, tmp_path, variable):
    from apps.catalog.models import Discount, RetiredSKU, Specification

    settings.MEDIA_ROOT = tmp_path
    category = Category.objects.create(slug="delete", name="دسته")
    attribute = Attribute.objects.create(name="رنگ")
    value = AttributeValue.objects.create(attribute=attribute, name="طلایی")
    product = Product.objects.create(
        title="حذف آزمایشی",
        slug="delete",
        primary_category=category,
        kind=Product.Kind.VARIABLE if variable else Product.Kind.SIMPLE,
    )
    if variable:
        product.variation_attributes.add(attribute)
    assign_parent_sku(product)
    variant = save_variant(
        Variant(product=product, price=100, stock=7), [value] if variable else []
    )
    Specification.objects.create(product=product, value=value)
    image = ProductImage.objects.create(product=product, file=upload(), alt="تصویر", cover=True)
    discount = Discount.objects.create(product=product, kind="percent", value=10)
    discount.variants.add(variant)
    unrelated = Product.objects.create(title="دیگر", slug="other", primary_category=category)
    url = reverse("admin:catalog_product_delete", args=[product.pk])
    assert "بله، حذف محصول" in staff.get(url).content.decode()
    assert Product.objects.filter(pk=product.pk).exists()
    assert staff.post(url, {}).status_code == 200
    assert Product.objects.filter(pk=product.pk).exists()
    response = staff.post(url, {"post": "yes"})
    assert response.status_code == 302, response.content.decode()
    assert not Product.objects.filter(pk=product.pk).exists()
    assert not Variant.objects.filter(pk=variant.pk).exists()
    assert not Discount.objects.filter(pk=discount.pk).exists()
    assert image.file.storage.exists(image.file.name)
    assert Product.objects.filter(pk=unrelated.pk).exists()
    assert AttributeValue.objects.filter(pk=value.pk).exists()
    assert Category.objects.filter(pk=category.pk).exists()
    assert RetiredSKU.objects.filter(pk=variant.sku).exists()


def test_descriptive_attributes_and_inactive_state(staff):
    from apps.catalog.models import Specification

    category = Category.objects.create(slug="desc", name="دسته")
    attribute = Attribute.objects.create(name="رنگ")
    first = AttributeValue.objects.create(attribute=attribute, name="طلایی")
    second = AttributeValue.objects.create(attribute=attribute, name="نقره‌ای")
    product = Product.objects.create(title="نمونه", slug="desc", primary_category=category)
    variant = save_variant(Variant(product=product, price=100, stock=7, active=False), [])
    url = reverse("admin:catalog_product_change", args=[product.pk])
    base = {
        **management(),
        "title": product.title,
        "slug": product.slug,
        "primary_category": category.pk,
        "publication": "draft",
        "simple_price": 100,
    }
    for value in (first, second):
        assert (
            staff.post(
                url, {**base, "descriptive_present": "True", "descriptive_values": [value.pk]}
            ).status_code
            == 302
        )
        assert list(
            Specification.objects.filter(product=product).values_list("value_id", flat=True)
        ) == [value.pk]
    response = staff.post(
        url, {**base, "descriptive_present": "True", "descriptive_values": [first.pk, second.pk]}
    )
    assert response.status_code == 200
    assert "لطفاً خطای زیر را برطرف کنید." in response.content.decode()
    assert staff.post(url, base).status_code == 302
    assert Specification.objects.filter(product=product, value=second).exists()
    assert staff.post(url, {**base, "descriptive_present": "True"}).status_code == 302
    assert not Specification.objects.filter(product=product).exists()
    variant.refresh_from_db()
    assert product.variants.count() == 1 and variant.stock == 7 and not variant.active


def test_conversion_retirement_and_identity(staff):
    from django.core.exceptions import ValidationError

    from apps.catalog.models import RetiredSKU
    from apps.catalog.services import sku_code

    category = Category.objects.create(slug="convert", name="دسته")
    attribute = Attribute.objects.create(name="رنگ")
    first = AttributeValue.objects.create(attribute=attribute, name="طلایی")
    second = AttributeValue.objects.create(attribute=attribute, name="نقره‌ای")
    product = Product.objects.create(title="نمونه", slug="convert", primary_category=category)
    variant = save_variant(
        Variant(product=product, price=100, stock=7, active=False, position=4), []
    )
    original = variant.sku
    url = reverse("admin:catalog_product_reconfigure", args=[product.pk])
    assert staff.post(url, {"variant": variant.pk, "values": [first.pk]}).status_code == 200
    assert (
        staff.post(url, {"variant": variant.pk, "values": [first.pk], "confirm": "on"}).status_code
        == 302
    )
    product.refresh_from_db()
    parent = product.catalog_sku
    assert product.kind == Product.Kind.VARIABLE and parent != original
    assert (
        staff.post(url, {"variant": variant.pk, "values": [second.pk], "confirm": "on"}).status_code
        == 302
    )
    assert list(variant.values.all()) == [second]
    assert staff.post(url, {"variant": variant.pk, "confirm": "on"}).status_code == 302
    product.refresh_from_db()
    variant.refresh_from_db()
    assert product.kind == Product.Kind.SIMPLE and product.catalog_sku == original
    assert (variant.sku, variant.stock, variant.price, variant.active, variant.position) == (
        original,
        7,
        100,
        False,
        4,
    )
    assert RetiredSKU.objects.filter(pk=parent).exists()
    with pytest.raises(ValidationError):
        sku_code(parent)


def test_delete_permission_csrf_and_rollback(staff, settings, tmp_path, monkeypatch):
    from django.core.exceptions import ValidationError
    from django.test import Client

    from apps.catalog.models import Discount, RetiredSKU
    from apps.catalog.services import delete_catalog_product

    settings.MEDIA_ROOT = tmp_path
    category = Category.objects.create(slug="safety", name="دسته")
    product = Product.objects.create(title="نمونه", slug="safety", primary_category=category)
    variant = save_variant(Variant(product=product, price=100), [])
    image = ProductImage.objects.create(product=product, file=upload(), alt="تصویر")
    discount = Discount.objects.create(product=product, kind="percent", value=10)
    url = reverse("admin:catalog_product_delete", args=[product.pk])
    restricted = Client()
    user = User.objects.create_user("09123456780", password="test-only", is_staff=True)
    restricted.post(reverse("admin:login"), {"username": user.mobile, "password": "test-only"})
    assert restricted.post(url, {"post": "yes"}).status_code == 403
    csrf = Client(enforce_csrf_checks=True)
    csrf.cookies.update(staff.cookies)
    assert csrf.post(url, {"post": "yes"}).status_code == 403
    other = Product.objects.create(title="دیگر", slug="foreign", primary_category=category)
    foreign = Discount.objects.create(product=other, kind="percent", value=10)
    foreign.variants.add(variant)
    response = staff.post(url, {"post": "yes"})
    assert response.status_code == 200 and "تخفیف وابسته" in response.content.decode()
    foreign.variants.clear()

    def fail(*args, **kwargs):
        raise ValidationError("خطای آزمایشی")

    monkeypatch.setattr(Product, "delete", fail)
    with pytest.raises(ValidationError):
        delete_catalog_product(product.pk)
    assert ProductImage.objects.filter(pk=image.pk).exists()
    assert Discount.objects.filter(pk=discount.pk).exists()
    assert Variant.objects.filter(pk=variant.pk).exists()
    assert not RetiredSKU.objects.filter(pk=variant.sku).exists()


def test_existing_variable_addition_auto_order_and_unsafe_conversion(staff):
    category = Category.objects.create(slug="order", name="دسته")
    attribute = Attribute.objects.create(name="رنگ")
    first = AttributeValue.objects.create(attribute=attribute, name="طلایی")
    second = AttributeValue.objects.create(attribute=attribute, name="نقره‌ای")
    product = Product.objects.create(
        title="نمونه", slug="order", primary_category=category, kind=Product.Kind.VARIABLE
    )
    product.variation_attributes.add(attribute)
    variant = save_variant(
        Variant(product=product, price=100, stock=7, active=False, position=4), [first]
    )
    url = reverse("admin:catalog_product_change", args=[product.pk])
    data = {
        **management(variants=(2, 1)),
        "title": product.title,
        "slug": product.slug,
        "primary_category": category.pk,
        "publication": "draft",
        "variants-0-id": variant.pk,
        "variants-0-price": 100,
        "variants-0-low_stock_threshold": 0,
        "variants-1-selected_values": [second.pk],
        "variants-1-price": 200,
        "variants-1-low_stock_threshold": 1,
        "variants-1-quantity": 3,
    }
    response = staff.post(url, data)
    assert response.status_code == 302, debug(response)
    variant.refresh_from_db()
    added = product.variants.exclude(pk=variant.pk).get()
    assert (added.position, added.active, added.stock) == (5, True, 3)
    assert (variant.position, variant.active, variant.stock) == (4, False, 7)
    convert = reverse("admin:catalog_product_reconfigure", args=[product.pk])
    for values in ([], [second.pk]):
        assert (
            staff.post(
                convert, {"variant": variant.pk, "values": values, "confirm": "on"}
            ).status_code
            == 200
        )
    assert list(variant.values.all()) == [first]
    assert product.variants.count() == 2


def test_product_changelist_hides_kind_only(staff):
    category = Category.objects.create(slug="list", name="دسته")
    simple = Product.objects.create(title="ساده", slug="simple-list", primary_category=category)
    variable = Product.objects.create(
        title="متغیر", slug="variable-list", primary_category=category, kind=Product.Kind.VARIABLE
    )
    attr = Attribute.objects.create(name="رنگ")
    value = AttributeValue.objects.create(attribute=attr, name="طلایی")
    variable.variation_attributes.add(attr)
    save_variant(Variant(product=simple, price=100), [])
    save_variant(Variant(product=variable, price=200), [value])
    url = reverse("admin:catalog_product_changelist")
    response = staff.get(url)
    assert response.status_code == 200
    html = response.content.decode()
    columns = (
        "title",
        "parent_sku",
        "translation_status",
        "status",
        "cover_preview",
        "prices",
        "inventory",
        "availability",
    )
    assert tuple(response.context["cl"].list_display) == (
        "action_checkbox",
        *columns,
        "delete_link",
    )
    assert "حذف محصولات انتخاب‌شده" in html
    assert "حذف محصول" in html
    assert 'class="column-kind' not in html
    assert 'class="field-kind' not in html
    for column in columns:
        assert f"column-{column}" in html
    assert simple.kind == Product.Kind.SIMPLE and variable.kind == Product.Kind.VARIABLE
    assert staff.get(url, {"kind__exact": "variable"}).context["cl"].result_count == 1
    for product in (simple, variable):
        assert (
            staff.get(reverse("admin:catalog_product_change", args=[product.pk])).status_code == 200
        )
        assert (
            staff.get(reverse("admin:catalog_product_reconfigure", args=[product.pk])).status_code
            == 200
        )


def test_saved_readiness(staff):
    from django.core.exceptions import ValidationError
    from django.test.utils import CaptureQueriesContext

    from apps.catalog.readiness import assess_product
    from apps.catalog.services import validate_publication

    category = Category.objects.create(name="دسته", slug="group")
    product = Product.objects.create(title="محصول", slug="sample", primary_category=category)
    url = reverse("admin:catalog_product_change", args=[product.pk])

    def assess():
        with CaptureQueriesContext(connection) as queries:
            result = assess_product(product.pk, show_inventory=True)
        assert all(q["sql"].startswith("SELECT") and "nextval" not in q["sql"] for q in queries)
        try:
            validate_publication(Product.objects.get(pk=product.pk))
        except ValidationError as error:
            assert result["blockers"] == error.messages
        else:
            assert not result["blockers"]
        return result, len(queries)

    assert assess()[0]["blockers"]
    ProductImage.objects.create(product=product, cover=True, file="test.webp", alt="تصویر")
    assert assess()[0]["blockers"]
    item = Variant(product=product, price=100)
    save_variant(item, [])
    result, _ = assess()
    assert not result["blockers"] and result["can_enable"] and result["warnings"]
    assert "آمادگی محصول" in staff.get(url).content.decode()
    category.active = False
    category.save()
    assert assess()[0]["blockers"]
    category.active = True
    category.save()
    Product.objects.filter(pk=product.pk).update(title="")
    assert assess()[0]["blockers"]
    Product.objects.filter(pk=product.pk).update(
        title="محصول", status="archived", selling_enabled=False
    )
    archived = assess_product(product.pk)
    assert not archived["can_enable"] and archived["blockers"]
    assert "physical" not in archived
    staff.logout()
    assert staff.get(url).status_code == 302


def test_variable_and_preview_readiness():
    from django.test.utils import CaptureQueriesContext

    from apps.catalog.readiness import assess_product

    category = Category.objects.create(name="دسته", slug="group")
    product = Product.objects.create(
        title="نمونه", slug="sample", primary_category=category, kind="variable", reserved_sku="P-1"
    )
    ProductImage.objects.create(product=product, cover=True, file="test.webp", alt="تصویر")
    attr = Attribute.objects.create(name="رنگ")
    product.variation_attributes.add(attr)
    counts = []
    for i in range(4):
        value = AttributeValue.objects.create(attribute=attr, name=str(i))
        save_variant(Variant(product=product, price=100, stock=1), [value])
        ProductImage.objects.create(product=product, file=f"{i}.webp", alt="تصویر")
        with CaptureQueriesContext(connection) as queries:
            result = assess_product(product.pk, show_inventory=True)
        assert not result["blockers"] and result["count"] == i + 1
        counts.append(len(queries))
    assert len(set(counts)) == 1
    product.variation_attributes.clear()
    assert assess_product(product.pk)["blockers"]
    preview = Product.objects.create(
        title="نمونه",
        slug="preview",
        primary_category=category,
        reserved_sku="P-2",
        selling_enabled=False,
        demo_key="awim-preview-test",
    )
    ProductImage.objects.create(product=preview, cover=True, file="test.webp", alt="تصویر")
    result = assess_product(preview.pk, show_inventory=True)
    assert not result["blockers"] and not result["can_enable"] and not result["warnings"]


def test_readiness_permissions_and_invalid_price(staff):
    from django.contrib.auth.models import Permission

    from apps.catalog.readiness import assess_product

    category = Category.objects.create(name="دسته", slug="group")
    product = Product.objects.create(title="محصول", slug="item", primary_category=category)
    url = reverse("admin:catalog_product_change", args=[product.pk])
    assert "قیمت پایه" in assess_product(product.pk, show_inventory=True)["warnings"][0]
    response = staff.post(
        url,
        {
            **management(),
            "title": "ویرایش",
            "slug": "item",
            "primary_category": category.pk,
            "simple_price": 0,
            "publication": "draft",
        },
    )
    assert response.context["adminform"].form.errors["simple_price"]
    assert response.context["readiness"]["product"].title == product.title
    user = User.objects.get(mobile="09123456789")
    user.is_superuser = False
    user.save(update_fields=["is_superuser"])
    assert staff.get(url).status_code == 403
    user.user_permissions.add(Permission.objects.get(codename="view_product"))
    response = staff.get(url)
    assert response.status_code == 200
    assert "physical" not in response.context["readiness"]
