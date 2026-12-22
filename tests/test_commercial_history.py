import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.urls import reverse

from apps.catalog.models import Category, CommercialChange
from apps.catalog.services import adjust_stock, save_variant
from tests.test_catalog_product_admin import management
from tests.test_catalog_product_admin import staff as staff
from tests.test_storefront import make_product

pytestmark = pytest.mark.django_db


@pytest.fixture
def item():
    return make_product(Category.objects.create(name="دسته", slug="ledger"), "item", publish=False)


def test_immutable(item):
    product, variant = item
    opening = CommercialChange.objects.get()
    assert opening.kind == "initial" and opening.delta == 3
    with pytest.raises(IntegrityError), transaction.atomic():
        CommercialChange.objects.update(reason="other")
    with pytest.raises(IntegrityError), transaction.atomic():
        opening.delete()
    with pytest.raises(ValidationError):
        adjust_stock(variant.pk, delta=1, reason=" ")
    adjust_stock(variant.pk, delta=1, operation="same", reason="count")
    with pytest.raises(IntegrityError):
        adjust_stock(variant.pk, delta=1, operation="same", reason="count")
    variant.refresh_from_db()
    assert variant.stock == 4 and CommercialChange.objects.count() == 2
    variant.price = 120
    with pytest.raises(ValidationError):
        save_variant(variant, [], reason="")
    variant.refresh_from_db()
    assert variant.price == 100


def test_admin_confirmation(staff, item):
    product, variant = item
    url = reverse("admin:catalog_product_change", args=[product.pk])
    data = {
        **management(),
        "title": product.title,
        "slug": product.slug,
        "primary_category": product.primary_category_id,
        "publication": "draft",
        "simple_price": 120,
        "simple_stock": 8,
    }
    form = staff.post(url, data).context["adminform"].form
    assert {"adjustment_reason", "confirm_price"} <= set(form.errors)
    assert (
        staff.post(url, {**data, "adjustment_reason": "شمارش", "confirm_price": "on"}).status_code
        == 302
    )
    assert list(
        CommercialChange.objects.filter(source="admin", actor_id__isnull=False).values_list(
            "kind", "delta"
        )
    ) == [("stock", 5), ("price", 20)]
    assert staff.get(reverse("admin:catalog_commercialchange_changelist")).status_code == 200
