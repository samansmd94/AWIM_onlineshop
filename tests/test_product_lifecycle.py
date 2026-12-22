from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from django.contrib import admin
from django.contrib.admin.models import LogEntry
from django.contrib.auth.models import Permission
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import close_old_connections, connection
from django.test import Client
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from apps.accounts.models import User
from apps.catalog.models import Category, Product, RetiredSKU
from apps.catalog.services import delete_catalog_product, restore_archived_product, set_status
from tests.test_storefront import make_product

pytestmark = pytest.mark.django_db
LIST = reverse("admin:catalog_product_changelist")
APPLY = reverse("admin:catalog_product_lifecycle")
PASSWORD = "fixture-password"


@pytest.fixture
def data(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    actor = User.objects.create_superuser("09123456777", password=PASSWORD)
    category = Category.objects.create(name="دسته", slug="sample")
    product, variant = make_product(category, "sample")
    return actor, set_status(product.pk, "archived"), variant


def login(client, actor):
    client.post(reverse("admin:login"), {"username": actor.mobile, "password": PASSWORD})


def change(p):
    return reverse("admin:catalog_product_change", args=[p.pk])


def bulk(client, key, *items):
    return client.post(
        LIST, {"action": key, "_selected_action": [p.pk for p in items]}, follow=True
    )


def confirm(client, p):
    page = client.get(change(p))
    token = next(iter(page.context["controls"].values()))
    response = client.post(APPLY, {"ticket": token})
    assert response.status_code == 200
    return {"ticket": response.context["ticket"], "confirm": "yes"}


def test_restore_ticket_and_history(client, data):
    actor, p, v = data
    login(client, actor)
    assert client.get(APPLY).status_code == 405
    payload = confirm(client, p)
    assert client.post(APPLY, {"ticket": payload["ticket"]}).status_code == 403
    assert client.post(APPLY, {**payload, "ticket": payload["ticket"] + "x"}).status_code == 403
    assert client.post(change(p), {"publication": "published"}).status_code == 403
    strict = Client(enforce_csrf_checks=True)
    strict.cookies = client.cookies
    assert strict.post(APPLY, payload).status_code == 403
    before = (p.catalog_sku, p.images.get().pk, v.pk, v.sku, v.price, v.stock)
    assert client.post(APPLY, payload).url == change(p)
    p.refresh_from_db()
    v.refresh_from_db()
    assert (p.catalog_sku, p.images.get().pk, v.pk, v.sku, v.price, v.stock) == before
    assert p.status == "draft" and not p.selling_enabled
    stamp = p.updated_at
    client.post(APPLY, payload)
    p.refresh_from_db()
    assert p.updated_at == stamp
    entry = LogEntry.objects.get()
    assert entry.user == actor and entry.object_id == str(p.pk)
    assert "بازیابی" in entry.change_message and "پیش‌نویس" in entry.change_message


def test_mixed_and_noop(client, data):
    actor, p, _ = data
    login(client, actor)
    d, _ = make_product(p.primary_category, "ready", publish=False)
    invalid = Product.objects.create(primary_category=p.primary_category, slug="bad", title="ناقص")
    published, _ = make_product(p.primary_category, "live")
    published.refresh_from_db()
    stamp = published.updated_at
    with CaptureQueriesContext(connection) as queries:
        r = bulk(client, "publish", p, d, invalid, published)
    print("mixed publish including redirect", len(queries))
    html = r.content.decode()
    for text in [
        "تغییرکرده ۱",
        "بدون تغییر ۱",
        "فاقد شرایط ۱",
        "نیازمند اصلاح ۱",
        "تصویر اصلی",
        "مجوز جداگانه",
    ]:
        assert text in html
    published.refresh_from_db()
    assert published.updated_at == stamp
    assert LogEntry.objects.count() == 1
    r = bulk(client, "draft", p)
    assert "تأیید بازگشت محصولات" in r.content.decode()
    other = set_status(d.pk, "archived")
    ticket = bulk(client, "draft", p, invalid).context["ticket"]
    r = client.post(
        APPLY, {"ticket": ticket, "confirm": "yes", "_selected_action": [other.pk]}, follow=True
    )
    assert r.status_code == 403
    r = client.post(APPLY, {"ticket": ticket, "confirm": "yes"}, follow=True)
    assert "از قبل پیش‌نویس ۱" in r.content.decode()
    p.refresh_from_db()
    other.refresh_from_db()
    assert p.status == "draft" and other.status == "archived"
    assert LogEntry.objects.count() == 2


@pytest.mark.parametrize(
    "perms",
    [
        [],
        ["view_product"],
        ["change_product"],
        ["view_product", "restore_archived_product"],
        ["change_product", "restore_archived_product"],
    ],
)
def test_authorization(client, data, perms):
    actor, p, _ = data
    login(client, actor)
    payload = confirm(client, p)
    actor.is_superuser = False
    actor.save()
    actor.user_permissions.set(
        Permission.objects.filter(content_type__app_label="catalog", codename__in=perms)
    )
    allowed = "change_product" in perms and "restore_archived_product" in perms
    page = client.get(change(p))
    assert ("بازیابی به پیش‌نویس" in page.content.decode()) == allowed
    assert client.post(APPLY, payload).status_code == (302 if allowed else 403)
    assert LogEntry.objects.count() == int(allowed)
    client.logout()
    assert client.post(APPLY, payload).url.startswith(reverse("admin:login"))
    actor.is_staff = False
    actor.save()
    with pytest.raises(PermissionDenied):
        restore_archived_product(p.pk, actor=actor, expected_version=p.updated_at.isoformat())


def test_invalid_preview_and_retirement(data):
    actor, p, v = data
    for target in ["published", "draft"]:
        with pytest.raises(ValidationError):
            set_status(p.pk, target)
    RetiredSKU.objects.create(code=v.sku)
    with pytest.raises(ValidationError):
        restore_archived_product(p.pk, actor=actor, expected_version=p.updated_at.isoformat())
    preview = Product.objects.create(
        title="نمونه",
        slug="preview",
        primary_category=p.primary_category,
        status="archived",
        selling_enabled=False,
        demo_key="awim-preview-sample",
        reserved_sku="EX-1",
    )
    restored = restore_archived_product(
        preview.pk, actor=actor, expected_version=preview.updated_at.isoformat()
    )
    assert (
        restored.development_preview and not restored.selling_enabled and restored.status == "draft"
    )
    assert RetiredSKU.objects.filter(code=v.sku).exists()


def test_stale_missing_denied_and_rollback(client, data, monkeypatch):
    actor, p, _ = data
    login(client, actor)
    payload = confirm(client, p)
    model_admin = admin.site._registry[Product]
    with monkeypatch.context() as m:
        m.setattr(model_admin, "log_change", lambda *args: (_ for _ in ()).throw(RuntimeError()))
        with pytest.raises(RuntimeError):
            client.post(APPLY, payload)
    p.refresh_from_db()
    assert p.status == "archived"
    with monkeypatch.context() as m:
        m.setattr(model_admin, "has_view_permission", lambda request, obj=None: obj is None)
        assert "بدون مجوز ۱" in client.post(APPLY, payload, follow=True).content.decode()
    p.save()
    assert "هم‌زمان ۱" in client.post(APPLY, payload, follow=True).content.decode()
    delete_catalog_product(p.pk)
    assert "هم‌زمان ۱" in client.post(APPLY, payload, follow=True).content.decode()
    assert not LogEntry.objects.exists()


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("operation", ["restore", "delete", "draft"])
def test_race(data, operation):
    actor, p, v = data
    barrier = Barrier(2)

    def worker(kind):
        close_old_connections()
        try:
            barrier.wait(timeout=10)
            if kind == "restore":
                restore_archived_product(
                    p.pk, actor=actor, expected_version=p.updated_at.isoformat()
                )
            elif kind == "delete":
                delete_catalog_product(p.pk)
            else:
                set_status(p.pk, "draft")
            return kind
        except (Product.DoesNotExist, ValidationError):
            return "rejected"
        finally:
            close_old_connections()

    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(worker, ["restore", operation]))
    if operation == "delete":
        assert "delete" in results and not Product.objects.filter(pk=p.pk).exists()
        assert RetiredSKU.objects.filter(code=v.sku).exists()
    else:
        assert results.count("restore") == 1
        p.refresh_from_db()
        assert p.status == "draft" and not p.selling_enabled
        assert p.variants.get().pk == v.pk


def test_variable_content_and_bulk_restoration(client, data):
    from apps.catalog.models import Attribute, AttributeValue, ProductImage, Specification, Variant
    from apps.catalog.services import save_variant

    actor, archived, _ = data
    login(client, actor)
    p = Product.objects.create(
        title="متغیر",
        title_en="Variable",
        description="آزمون",
        primary_category=archived.primary_category,
        kind="variable",
        slug="variable",
        reserved_sku="VAR",
    )
    attr = Attribute.objects.create(name="رنگ")
    p.variation_attributes.add(attr)
    for index in range(2):
        value = AttributeValue.objects.create(attribute=attr, name=str(index))
        v = save_variant(Variant(product=p, price=100 + index, stock=index), [value])
        ProductImage.objects.create(product=p, variant=v, file=f"{index}.webp", alt="تصویر")
    Specification.objects.create(product=p, value=value)
    p = set_status(p.pk, "archived")

    def state():
        p.refresh_from_db()
        return (
            p.title,
            p.title_en,
            p.description,
            p.kind,
            p.catalog_sku,
            p.primary_category_id,
            list(p.variants.values("pk", "sku", "price", "stock", "values")),
            list(p.images.values()),
            list(p.specification_set.values()),
            list(p.variation_attributes.values()),
        )

    before = state()
    ticket = bulk(client, "draft", p, archived).context["ticket"]
    with CaptureQueriesContext(connection) as queries:
        response = client.post(APPLY, {"ticket": ticket, "confirm": "yes"})
    print("restore two", len(queries))
    assert response.status_code == 302 and before == state()
    archived.refresh_from_db()
    assert p.status == archived.status == "draft"
    assert not p.selling_enabled and not archived.selling_enabled
    assert LogEntry.objects.filter(user=actor).count() == 2


def test_persian_permission_choices(client, data):
    actor, _, _ = data
    login(client, actor)
    for url in [
        reverse("admin:auth_group_add"),
        reverse("admin:accounts_user_change", args=[actor.pk]),
    ]:
        page = client.get(url)
        assert page.status_code == 200
        assert "اجازهٔ بازیابی محصولات بایگانی‌شده به پیش‌نویس" in page.content.decode()


def test_unified_security_and_history(client, data, monkeypatch):
    actor, p, _ = data
    login(client, actor)
    live, _ = make_product(p.primary_category, "live")
    draft, _ = make_product(p.primary_category, "draft", publish=False)
    stamp = draft.updated_at
    page = bulk(client, "draft", live, p, draft)
    payload = {"ticket": page.context["ticket"], "confirm": "yes"}
    assert client.get(page.context["cancel_url"]).status_code == 200
    assert not LogEntry.objects.exists()
    assert Product.objects.get(pk=live.pk).status == "published"
    assert Product.objects.get(pk=p.pk).status == "archived"
    assert client.post(APPLY, {**payload, "ticket": payload["ticket"] + "x"}).status_code == 403
    with monkeypatch.context() as m:
        m.setattr("django.core.signing.TimestampSigner.timestamp", lambda self: "0")
        expired = bulk(client, "draft", p).context["ticket"]
    assert client.post(APPLY, {**payload, "ticket": expired}).status_code == 403
    second = Client()
    login(second, User.objects.create_superuser("09123456778", password=PASSWORD))
    assert second.post(APPLY, payload).status_code == 403
    assert not LogEntry.objects.exists()
    result = client.post(APPLY, payload, follow=True).content.decode()
    for detail in [
        "انتخاب‌شده ۳",
        "بازگشت به پیش‌نویس ۱",
        "بازیابی از بایگانی ۱",
        "از قبل پیش‌نویس ۱",
    ]:
        assert detail in result
    client.post(APPLY, payload)
    for item in [live, p, draft]:
        item.refresh_from_db()
        assert item.status == "draft"
    assert draft.updated_at == stamp and live.selling_enabled and not p.selling_enabled
    assert LogEntry.objects.count() == 2
    for item in (live, p):
        entry = LogEntry.objects.get(object_id=str(item.pk), user=actor)
        assert ("بازیابی" in entry.change_message) == (item == p)


def test_unified_permissions_stale_and_invalid(client, data):
    actor, p, v = data
    login(client, actor)
    live, _ = make_product(p.primary_category, "live")

    def plan():
        return {"ticket": bulk(client, "draft", p, live).context["ticket"], "confirm": "yes"}

    stale = plan()
    set_status(live.pk, "archived")
    RetiredSKU.objects.create(code=v.sku)
    html = client.post(APPLY, stale, follow=True).content.decode()
    assert "هم‌زمان ۱" in html and "نیازمند اصلاح ۱" in html
    assert not LogEntry.objects.exists()
    pending = plan()
    actor.is_superuser = False
    actor.save()
    actor.user_permissions.add(Permission.objects.get(codename="change_product"))
    assert "بدون مجوز ۲" in client.post(APPLY, pending, follow=True).content.decode()
    fresh, _ = make_product(p.primary_category, "fresh")
    result = bulk(client, "draft", p, fresh)
    assert "بدون مجوز ۱" in result.content.decode()
    assert Product.objects.get(pk=fresh.pk).status == "draft"
    assert Product.objects.get(pk=p.pk).status == "archived"
    assert LogEntry.objects.count() == 1


def test_unified_hidden_selection(client, data, monkeypatch):
    actor, p, _ = data
    login(client, actor)
    hidden, _ = make_product(p.primary_category, "hidden", title="نام محرمانه")
    model_admin = admin.site._registry[Product]
    with monkeypatch.context() as m:
        m.setattr(model_admin, "has_view_permission", lambda request, obj=None: obj != hidden)
        page = bulk(client, "draft", hidden, p)
        assert hidden.title not in page.content.decode()
        assert "بدون مجوز ۱" in page.content.decode()
    result = client.post(APPLY, {"ticket": page.context["ticket"], "confirm": "yes"}, follow=True)
    assert "بدون مجوز ۱" in result.content.decode()
    assert Product.objects.get(pk=hidden.pk).status == "published"
    assert Product.objects.get(pk=p.pk).status == "draft"
