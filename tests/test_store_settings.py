import pytest
from django.urls import reverse

from apps.accounts.models import User
from apps.cart.services import ShoppingError
from apps.catalog.models import Category
from apps.catalog.services import set_status
from apps.payments.models import MockReceipt
from apps.payments.services import initiate, verify
from apps.store.models import PolicyRevision, StoreSettings
from tests.test_catalog_product_admin import management
from tests.test_catalog_product_admin import staff as staff
from tests.test_orders import merchandise as merchandise
from tests.test_payments import purchase as purchase
from tests.test_storefront import make_product

pytestmark = pytest.mark.django_db


def test_policies(staff):
    path = reverse("admin:store_policyrevision_add")
    data = {"page": "privacy", "body": "اولین نگارش", "body_en": "First policy"}
    info = reverse("catalog:info", args=["privacy"])
    assert staff.post(path, data).status_code == 302
    assert data["body"] not in staff.get(info).content.decode()
    assert staff.post(path, {**data, "published": "on"}).status_code == 302
    assert data["body"] in staff.get(info).content.decode()
    assert PolicyRevision.objects.count() == 2
    user = User.objects.get()
    user.is_superuser = False
    user.save()
    assert staff.post(path, data).status_code == 403


def test_suspension(purchase):
    user, order, _ = purchase
    config = StoreSettings.objects.create(suspended=True)
    with pytest.raises(ShoppingError):
        initiate(order.pk, user)
    config.suspended = False
    config.save()
    attempt = initiate(order.pk, user)
    config.suspended = True
    config.save()
    MockReceipt.objects.create(attempt=attempt, outcome="success")
    assert verify(attempt).state == "verified"


def test_redirect(staff):
    p, v = make_product(Category.objects.create(name="تست", slug="store-test"), "original")
    url = reverse("admin:catalog_product_change", args=[p.pk])
    for slug in ("second", "third"):
        assert (
            staff.post(
                url,
                {
                    **management(),
                    "publication": "published",
                    "title": p.title,
                    "slug": slug,
                    "primary_category": p.primary_category_id,
                },
            ).status_code
            == 302
        )
    first = reverse("catalog:detail", args=["original"])
    assert staff.get(first).url == reverse("catalog:detail", args=["third"])
    set_status(p.pk, "archived")
    assert staff.get(first).status_code == 404
