import pytest
from django.urls import reverse
from django.utils import timezone

from apps.catalog.models import (
    Attribute,
    AttributeValue,
    Category,
    Discount,
    Product,
    ProductImage,
    Specification,
    Variant,
)
from apps.catalog.services import save_variant, set_status

pytestmark = pytest.mark.django_db


def make_product(category, slug, title="انگشتر يک", price=100, stock=3, publish=True):
    product = Product.objects.create(primary_category=category, slug=slug, title=title)
    variant = save_variant(Variant(product=product, price=price, stock=stock), [])
    ProductImage.objects.create(product=product, file="catalog/test.webp", cover=True, alt=title)
    if publish:
        set_status(product.pk, Product.Status.PUBLISHED)
    return product, variant


def test_visibility_home_search_and_category(client):
    root = Category.objects.create(name="دسته", slug="root")
    child = Category.objects.create(name="فرزند", slug="child", parent=root)
    visible, _ = make_product(child, "visible")
    private, _ = make_product(root, "private", publish=False)
    assert client.get(reverse("home")).status_code == 200
    response = client.get(reverse("catalog:category", args=[root.slug]))
    assert [r["product"] for r in response.context["page"]] == [visible]
    results = client.get(reverse("catalog:suggestions"), {"q": "یک"}).json()["results"]
    assert len(results) == 1 and results[0]["url"].endswith("/visible/")
    assert client.get(reverse("catalog:detail", args=[private.slug])).status_code == 404
    root.active = False
    root.save()
    assert client.get(reverse("catalog:detail", args=[visible.slug])).status_code == 404


def test_sorted_pagination_partial_and_query_bound(client, django_assert_max_num_queries):
    category = Category.objects.create(name="دسته", slug="test")
    for i in range(23):
        make_product(category, f"p{i}", price=i + 100)
    url = reverse("catalog:products")
    with django_assert_max_num_queries(12):
        response = client.get(url, {"sort": "-price"})
    assert response.context["page"].paginator.count == 23
    assert len(response.context["page"]) == 20
    assert response.context["page"][0]["price"].effective == 122
    partial = client.get(url, {"sort": "-price", "page": 2}, HTTP_HX_REQUEST="true")
    assert len(partial.context["page"]) == 3
    assert b'id="listing-results"' in partial.content and b"<html" not in partial.content


def test_combined_variant_filters_and_quantity(client):
    c = Category.objects.create(name="دسته", slug="test")
    a = Attribute.objects.create(name="رنگ")
    b = Attribute.objects.create(name="اندازه")
    red = AttributeValue.objects.create(attribute=a, name="قرمز")
    blue = AttributeValue.objects.create(attribute=a, name="آبی")
    small = AttributeValue.objects.create(attribute=b, name="کوچک")
    large = AttributeValue.objects.create(attribute=b, name="بزرگ")
    p = Product.objects.create(
        primary_category=c, slug="variable", title="متغیر", kind=Product.Kind.VARIABLE
    )
    p.variation_attributes.add(a, b)
    first = save_variant(Variant(product=p, price=100, stock=2), [red, small])
    second = save_variant(Variant(product=p, price=200, stock=4), [blue, large])
    ProductImage.objects.create(product=p, file="catalog/test.webp", cover=True, alt="تصویر")
    set_status(p.pk, Product.Status.PUBLISHED)
    url = reverse("catalog:products")
    assert client.get(url, {"value": [red.pk, large.pk]}).context["page"].paginator.count == 0
    assert (
        client.get(url, {"value": [blue.pk, large.pk], "max": 150}).context["page"].paginator.count
        == 0
    )
    assert (
        client.get(url, {"value": [blue.pk, large.pk]}).context["page"][0]["price"].effective == 200
    )
    detail = reverse("catalog:detail", args=[p.slug])
    assert client.get(detail).context["selected"] is None
    assert (
        client.get(detail, {"variant": second.pk, "quantity": 4}).context["selected"]["price"]
        == 200
    )
    assert client.get(detail, {"variant": first.pk, "quantity": 3}).status_code == 400
    _, foreign = make_product(c, "other")
    assert client.get(detail, {"variant": foreign.pk}).status_code == 404
    first.refresh_from_db()
    assert first.stock == 2


def test_offer_boundaries_and_information(client):
    c = Category.objects.create(name="دسته", slug="test")
    p, _ = make_product(c, "offer")
    d = Discount.objects.create(product=p, kind="percent", value=20, starts_at=timezone.now())
    url = reverse("catalog:offers")
    assert client.get(url).context["page"][0]["price"].effective == 80
    d.ends_at = timezone.now()
    d.save()
    assert client.get(url).context["page"].paginator.count == 0
    for slug in ("about", "contact", "faq", "shipping", "returns", "privacy", "terms"):
        assert client.get(reverse("catalog:info", args=[slug])).status_code == 200
    assert client.post(url).status_code == 405


def test_variant_specific_image_fallback_and_disabled_sale(client):
    category = Category.objects.create(name="دسته", slug="test")
    product, variant = make_product(category, "image")
    url = reverse("catalog:detail", args=[product.slug])
    assert client.get(url).context["selected"]["image"].endswith("catalog/test.webp")
    ProductImage.objects.create(
        product=product, variant=variant, file="catalog/variant.webp", alt="تنوع"
    )
    assert client.get(url).context["selected"]["image"].endswith("catalog/variant.webp")
    product.selling_enabled = False
    product.save(update_fields=["selling_enabled"])
    assert client.get(url).context["selected"]["stock"] == 0
    assert client.get(url, {"variant": variant.pk, "quantity": 1}).status_code == 400
    assert (
        client.get(reverse("catalog:products"), {"available": 1}).context["page"].paginator.count
        == 0
    )


def test_error_templates_and_unsafe_methods(client):
    from django.template.loader import render_to_string

    response = client.get("/not-a-real-page/")
    assert response.status_code == 404
    assert "صفحه پیدا نشد" in response.content.decode()
    assert "خطایی رخ داد" in render_to_string("500.html")
    assert "دسترسی مجاز نیست" in render_to_string("403.html")
    assert client.post(reverse("catalog:suggestions")).status_code == 405


def test_editorial_design_and_local_assets(client):
    Category.objects.create(name="انگشتر", slug="rings")
    Category.objects.create(name="دسته دیگر", slug="other")
    html = client.get(reverse("home")).content.decode()
    assert "دنیایی در حرکت" in html
    assert 'content="noindex, follow"' in html
    assert "/static/awim/brand/icons/favicon.svg" in html
    assert 'class="awim-motion-symbol"' in html
    assert html.count('data-motion-scene="tile"') == 8
    assert f'action="{reverse("catalog:search")}"' in html
    assert "/static/awim/storefront/motion/headphones.webp" in html
    assert reverse("catalog:category", args=["rings"]) not in html.split("<main", 1)[0]
    assert "تازه‌های فروشگاه" not in html and "منتخب آویم" not in html
    assert "/static/generated/htmx.min.js" in html
    assert "hero-ring" not in html
    assert 'href="/wishlist/"' in html
    assert 'href="/cart/"' in html


def test_demo_preview_preserves_nonlegacy_images(settings, tmp_path):
    from django.core.files.base import ContentFile

    from apps.catalog.demo_photos import demo_preview
    from apps.catalog.management.commands.load_demo_catalog import illustration

    settings.MEDIA_ROOT = tmp_path
    category = Category.objects.create(name="انگشتر", slug="rings")
    product = Product.objects.create(
        primary_category=category, slug="demo-rings-01", title="نمونه", demo_key="demo-rings-01"
    )
    image = ProductImage(product=product, cover=True, alt="نمونه")
    image.file.save("demo.webp", illustration(0), save=False)
    original = image.file.name
    assert demo_preview(product, image).endswith("/rings.webp")
    assert image.file.name == original
    image.file.save("staff.webp", ContentFile(b"not legacy artwork"), save=False)
    assert demo_preview(product, image) == ""


def test_gallery_controls_and_ownership(client):
    category = Category.objects.create(name="گالری", slug="gallery")
    product, variant = make_product(category, "gallery")
    other, _ = make_product(category, "other-gallery")
    ProductImage.objects.create(product=other, file="catalog/foreign.webp", alt="دیگر")
    url = reverse("catalog:detail", args=[product.slug])
    response = client.get(url)
    assert len(response.context["gallery"]) == 1
    assert response.content.count(b"data-gallery ") == 1
    assert b"data-gallery-controls hidden" in response.content
    ProductImage.objects.create(
        product=product, variant=variant, file="catalog/dedicated.webp", alt="تنوع"
    )
    response = client.get(url)
    html = response.content.decode()
    assert response.context["cover"].file.name == "catalog/dedicated.webp"
    assert len(response.context["gallery"]) == 2
    assert "catalog/foreign.webp" not in html.split('class="detail-info"')[0]
    assert "تصویر قبلی" in html and "تصویر بعدی" in html
    assert 'data-gallery aria-current="true"' in html


def test_compact_navigation_destinations(client):
    Category.objects.create(name="دسته فعال", slug="visible-menu")
    Category.objects.create(name="دسته پنهان", slug="hidden-menu", active=False)
    html = client.get(reverse("home")).content.decode()
    menu = html.split('class="glass category-menu-panel"')[1].split('class="desktop-nav"')[0]
    for url in (
        "/",
        "/products/",
        "/offers/",
        "/info/about/",
        "/info/contact/",
        "/account/sign-in/",
        "/department/jewelry/",
    ):
        assert f'href="{url}"' in menu
    assert "/category/visible-menu/" not in menu
    assert "/category/hidden-menu/" not in menu


def test_authenticated_compact_navigation(client):
    from apps.accounts.models import User
    from apps.accounts.session import CUSTOMER_BACKEND, SESSION_CONTEXT

    user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
    client.force_login(user, backend=CUSTOMER_BACKEND)
    session = client.session
    session[SESSION_CONTEXT] = "customer"
    session.save()
    response = client.get(reverse("accounts:dashboard"))
    assert response.status_code == 200
    html = response.content.decode()
    menu = html.split('class="glass category-menu-panel"')[1].split('class="desktop-nav"')[0]
    assert 'href="/account/"' in menu
    assert 'href="/account/sign-in/"' not in menu


def test_gallery_empty_component():
    from django.template.loader import render_to_string

    html = render_to_string("components/product_gallery.html", {"gallery": []})
    assert "تصویری موجود نیست." in html
    assert 'id="main-photo"' not in html
    assert "data-gallery-controls hidden" in html


def test_mobile_logout_and_collapsed_categories(client):
    from apps.accounts.models import User
    from apps.accounts.session import CUSTOMER_BACKEND, SESSION_CONTEXT

    html = client.get(reverse("home")).content.decode()
    assert '<details class="menu-categories">' in html
    assert 'class="compact-navigation mobile-logout"' not in html
    user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
    client.force_login(user, backend=CUSTOMER_BACKEND)
    session = client.session
    session[SESSION_CONTEXT] = "customer"
    session.save()
    html = client.get(reverse("home")).content.decode()
    menu = html.split('class="glass category-menu-panel"')[1].split('class="desktop-nav"')[0]
    assert 'class="compact-navigation mobile-logout"' in menu
    assert reverse("accounts:confirm_sign_out") in menu
    assert 'data-confirm-open="customer-logout"' in menu
    assert "desktop-logout" in html
    assert html.count('id="customer-logout"') == 1
    assert client.get(reverse("accounts:sign_out")).status_code == 405


def test_home_department_shows_products_without_subcategory_links(client):
    response = client.get(reverse("catalog:department", args=["home"]))
    assert response.status_code == 200
    assert 'data-story="home"' in response.content.decode()
    for category in Category.objects.filter(parent__slug="awim-home"):
        url = reverse("catalog:category", args=[category.slug])
        assert url not in response.content.decode()
        assert client.get(url).url == reverse("catalog:department", args=["home"])
    assert 'id="department-products"' in response.content.decode()
    assert client.get(reverse("catalog:department", args=["unknown"])).status_code == 404


def test_awim_stories_reuse_catalog_scenes(client):
    from django.contrib.staticfiles import finders

    from apps.catalog.departments import DEPARTMENTS

    homepage = client.get(reverse("home")).content.decode()
    assert homepage.count("data-hero-template=") == 9
    for department in DEPARTMENTS:
        key = department.key
        url = reverse("catalog:department", args=[key])
        landing = client.get(url)
        assert f'data-hero-choice="{key}"' in homepage
        assert f'data-story="{key}"' in landing.content.decode()
        story = landing.context["story"]
        assert story["frames"]
        timestamps = [frame["start"] for frame in story["frames"]]
        assert timestamps == sorted(set(timestamps))
        for frame in story["frames"]:
            assert finders.find(frame["image"])
            if frame["mobile"]:
                assert finders.find(frame["mobile"])
        assert "awim-story-links" not in landing.content.decode()


def test_awim_browser_favicons_have_transparent_canvas():
    from pathlib import Path
    from xml.etree import ElementTree

    from django.contrib.staticfiles.finders import find
    from PIL import Image

    svg = ElementTree.fromstring(Path(find("awim/brand/icons/favicon.svg")).read_text())
    assert svg.find("{*}rect") is None
    assert all(path.get("class") != "ground" for path in svg.findall("{*}path"))
    with Image.open(find("awim/brand/icons/favicon.ico")) as icon:
        assert icon.ico.sizes() == {(16, 16), (32, 32), (48, 48)}
        for size in icon.ico.sizes():
            assert icon.ico.getimage(size).convert("RGBA").getchannel("A").getextrema() == (
                0,
                255,
            )
    for size in (16, 32, 48):
        with Image.open(find(f"awim/brand/icons/icon-{size}.png")) as png:
            assert png.getchannel("A").getextrema() == (0, 255)


def test_phase_three_catalog_discovery(client):
    category = Category.objects.create(slug="discovery", name="کالای آزمایشی")
    first, variant = make_product(category, "first", title="هدفون Sony WH-CH520")
    second, _ = make_product(category, "second", title="کاور هدفون")
    hidden, _ = make_product(category, "hidden", title=first.title, publish=False)
    suggestions = reverse("catalog:suggestions")
    response = client.get(suggestions, {"q": "sony wh ch۵۲۰"})
    results = response.json()["results"]
    assert [item["title"] for item in results] == [first.title]
    assert results[0]["department"] == category.name
    assert client.get(suggestions, {"q": variant.sku}).json()["results"][0]["title"] == first.title
    assert client.get(reverse("catalog:quick", args=[hidden.slug])).status_code == 404
    assert client.get(reverse("catalog:quick", args=[first.slug])).status_code == 200
    comparison = reverse("catalog:compare")
    assert client.get(comparison, {"product": [first.slug, second.slug]}).status_code == 400
    attribute = Attribute.objects.create(name="جنس")
    for product in (first, second):
        value = AttributeValue.objects.create(attribute=attribute, name=product.slug)
        Specification.objects.create(product=product, value=value)
    assert client.get(comparison, {"product": [first.slug, second.slug]}).status_code == 200
    assert client.get(comparison, {"product": [first.slug, hidden.slug]}).status_code == 400
    assert client.get(comparison, {"product": list("abcde")}).status_code == 400
    recent = client.get(reverse("catalog:recent"), {"product": [hidden.slug, first.slug]})
    assert [item["title"] for item in recent.json()["results"]] == [first.title]


def test_phase_three_cart_summary_is_private(client):
    url = reverse("cart:summary")
    assert client.get(url).url == reverse("cart:page")
    response = client.get(url, HTTP_HX_REQUEST="true")
    assert response.status_code == 200
    assert "private" in response.headers["Cache-Control"]
    assert "سبد خرید خالی است." in response.content.decode()


def test_phase_three_typo_tolerance_and_priority(client):
    category = Category.objects.create(slug="typo", name="دسته")
    exact, variant = make_product(category, "exact", title="هدفون Sony")
    make_product(category, "near", title="هدفون Soney")
    make_product(category, "private-typo", title="هدفون Sny", publish=False)
    make_product(category, "unrelated", title="کاور سامسونگ")

    def hits(query):
        response = client.get(reverse("catalog:suggestions"), {"q": query})
        return [item["title"] for item in response.json()["results"]]

    assert hits("هدفون Sony")[0] == exact.title
    assert hits(variant.sku) == [exact.title]
    for query in ("Sny", "Soiny", "Snoy", "هدوفن Sony", "هفون Sony", "هدفوون Sony"):
        if query == "Sny":
            # Very short tokens stay exact.
            assert not hits(query)
        else:
            assert exact.title in hits(query)
    assert not hits("هدوفن Snoy")  # One typo per query.
    assert not hits("سونی")
    assert not hits("تلفن Sony")


def test_phase_three_quick_variant_and_mini_cart_mutation(client):
    category = Category.objects.create(slug="quick-variable", name="دسته")
    attribute = Attribute.objects.create(name="رنگ")
    red = AttributeValue.objects.create(attribute=attribute, name="قرمز")
    blue = AttributeValue.objects.create(attribute=attribute, name="آبی")
    product = Product.objects.create(
        primary_category=category,
        slug="quick-variable",
        title="محصول متغیر",
        kind=Product.Kind.VARIABLE,
    )
    product.variation_attributes.add(attribute)
    available = save_variant(Variant(product=product, price=800, stock=4), [red])
    sold_out = save_variant(Variant(product=product, price=900, stock=0), [blue])
    ProductImage.objects.create(product=product, file="catalog/test.webp", cover=True, alt="تصویر")
    set_status(product.pk, Product.Status.PUBLISHED)
    quick = reverse("catalog:quick", args=[product.slug])
    headers = {"HTTP_HX_REQUEST": "true"}
    assert client.get(quick, **headers).context["selected"] is None
    selected = client.get(quick, {"variant": available.pk}, **headers)
    assert selected.context["selected"]["price"] == 800
    assert b"data-single-purchase" in selected.content
    assert (
        b"data-single-purchase"
        not in client.get(quick, {"variant": sold_out.pk}, **headers).content
    )
    assert client.get(quick, {"variant": 0}, **headers).context["invalid_variant"]
    assert client.get(quick, {"variant": available.pk}).status_code == 200
    assert (
        client.post(
            reverse("cart:action", args=["add"]),
            {
                "product": product.pk,
                "variant": available.pk,
                "quantity": 1,
            },
        ).status_code
        == 302
    )

    update = reverse("cart:action", args=["update"])
    changed = client.post(
        update, {"variant": available.pk, "quantity": 3}, HTTP_X_AWIM_MINI_CART="1"
    )
    assert changed.status_code == 200 and changed.context["units"] == 3
    assert changed.context["total"] == 2400
    denied = client.post(
        update, {"variant": available.pk, "quantity": 9}, HTTP_X_AWIM_MINI_CART="1"
    )
    assert denied.status_code == 422 and denied.context["total"] == 2400
    from django.test import Client

    assert Client().get(reverse("cart:summary"), **headers).context["units"] == 0
    removed = client.post(
        reverse("cart:action", args=["remove"]),
        {
            "variant": available.pk,
        },
        HTTP_X_AWIM_MINI_CART="1",
    )
    assert removed.status_code == 200 and removed.context["units"] == 0
    assert removed.context["total"] == 0


def test_related_products_visibility_relevance_and_bounded_queries(
    client, django_assert_max_num_queries
):
    department = Category.objects.create(slug="related-department", name="دسته")
    other = Category.objects.create(slug="unrelated-department", name="دسته دیگر")
    attribute = Attribute.objects.create(name="جنس")
    shared = AttributeValue.objects.create(attribute=attribute, name="فلز")
    color = Attribute.objects.create(name="رنگ")
    blue = AttributeValue.objects.create(attribute=color, name="آبی")
    subject, _ = make_product(department, "related-subject")
    relevant, _ = make_product(department, "related-relevant")
    for product in (subject, relevant):
        Specification.objects.create(product=product, value=shared)
        Specification.objects.create(product=product, value=blue)
    fallbacks = [make_product(department, f"related-fallback-{i}")[0] for i in range(5)]
    archived, _ = make_product(department, "related-archived")
    set_status(archived.pk, Product.Status.ARCHIVED)
    draft, _ = make_product(department, "related-draft", publish=False)
    foreign, _ = make_product(other, "related-foreign")
    for product in (archived, draft, foreign):
        Specification.objects.create(product=product, value=shared)

    # Equal publication timestamps exercise the stable primary-key tiebreaker.
    Product.objects.filter(pk__in=[p.pk for p in fallbacks]).update(published_at=timezone.now())
    url = reverse("catalog:detail", args=[subject.slug])
    with django_assert_max_num_queries(21):
        response = client.get(url)
    assert response.status_code == 200
    actual = [item["product"].pk for item in response.context["related"]]
    assert actual == [relevant.pk, *[p.pk for p in fallbacks[:3]]]

    # More eligible candidates must not expand the query budget or response size.
    for i in range(12):
        candidate, _ = make_product(department, f"related-extra-{i}")
        Product.objects.filter(pk=candidate.pk).update(published_at=fallbacks[0].created_at)
    with django_assert_max_num_queries(21):
        expanded = client.get(url)
    assert [item["product"].pk for item in expanded.context["related"]] == actual
