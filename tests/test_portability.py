import csv
from io import StringIO

import pytest
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from apps.accounts.models import User
from apps.catalog.models import (
    Attribute,
    AttributeValue,
    Category,
    CommercialChange,
    Product,
    Variant,
)
from apps.catalog.portability import FIELDS, export, parse
from tests.test_catalog_product_admin import staff as staff

pytestmark = pytest.mark.django_db


@pytest.fixture
def row():
    Category.objects.create(name="گروه", slug="bundle")
    return dict(
        category="bundle",
        slug="lamp",
        title="چراغ",
        kind="simple",
        parent_sku="NEW",
        sku="NEW",
        price="120",
        stock="3",
    )


def preview(staff, *rows):
    data = StringIO()
    writer = csv.DictWriter(data, FIELDS)
    writer.writeheader()
    writer.writerows(rows)
    return staff.post(
        reverse("admin:catalog_product_csv"),
        {"catalog": SimpleUploadedFile("catalog.csv", data.getvalue().encode()), "reason": "شمارش"},
    )


def execute(staff, response):
    return staff.post(
        reverse("admin:catalog_product_csv"),
        {"ticket": response.context["ticket"], "confirm": "yes"},
    )


def test_csv(staff, row):
    preview_page = preview(staff, row)
    assert not Product.objects.exists()
    assert execute(staff, preview_page).status_code == 302
    assert execute(staff, preview_page).status_code == 200
    p = Product.objects.get()
    assert p.status == "draft" and not p.selling_enabled
    p.title = "=formula"
    p.save()
    data = export(Product.objects.all())
    assert b"'=formula" in data
    change = parse(data)[0]
    change.update(price="150", stock="8")
    ticket = preview(staff, change)
    Variant.objects.update(stock=4)
    assert execute(staff, ticket).status_code == 200
    assert Variant.objects.get().price == 120
    assert execute(staff, preview(staff, change)).status_code == 302
    assert Variant.objects.get().stock == 8 and CommercialChange.objects.count() == 3
    assert Product.objects.get().title == "=formula"


def test_variable(staff, row):
    attr = Attribute.objects.create(name="رنگ")
    rows = [
        dict(
            row,
            sku=f"NEW-{i}",
            kind="variable",
            options=AttributeValue.objects.create(attribute=attr, name=name).pk,
        )
        for i, name in enumerate(["قرمز", "سبز"])
    ]
    assert execute(staff, preview(staff, *rows)).status_code == 302
    assert Product.objects.count() == 1 and Variant.objects.count() == 2


def test_invalid(staff, row):
    for raw in [b"\xff", b"bad", b"\x00"]:
        with pytest.raises(ValidationError):
            parse(raw)
    for bad in [row, dict(row, sku="OTHER", parent_sku="OTHER", slug="other", category="missing")]:
        assert not preview(staff, row, bad).context.get("ticket")
    assert not Product.objects.exists()
    User.objects.update(is_superuser=False)
    assert preview(staff, row).status_code == 403


def test_rollback(staff, row):
    second = dict(row, sku="SECOND", parent_sku="SECOND", slug="second")
    page = preview(staff, row, second)
    assert execute(staff, preview(staff, second)).status_code == 302
    assert execute(staff, page).status_code == 200
    assert list(Variant.objects.values_list("sku", flat=True)) == ["SECOND"]
    assert CommercialChange.objects.count() == 1


def test_ticket_integrity(staff, row):
    from unittest.mock import patch

    from django.test import Client

    url = reverse("admin:catalog_product_csv")
    response = preview(staff, row)
    ticket = response.context["ticket"]
    data = {"ticket": ticket, "confirm": "yes"}
    assert staff.post(url, {**data, "ticket": ticket + "x"}).status_code == 200
    other = User.objects.create_superuser("09123456770", password="another-password")
    client = Client()
    client.post(reverse("admin:login"), {"username": other.mobile, "password": "another-password"})
    assert client.post(url, data).status_code == 403
    with patch("django.core.signing.time.time", return_value=4102444800):
        assert staff.post(url, data).status_code in {200, 302}
    assert not Product.objects.exists()
