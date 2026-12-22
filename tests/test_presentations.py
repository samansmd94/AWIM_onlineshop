import pytest
from django.core.exceptions import ValidationError
from django.urls import reverse

from apps.catalog.models import Category, DepartmentPresentation
from tests.test_storefront import make_product

pytestmark = pytest.mark.django_db


def test_department(client):
    root = Category.objects.create(slug="new-root", name="جدید")
    obj = DepartmentPresentation.objects.create(root=root, key="new", title="جدید", title_en="New")
    url = reverse("catalog:department", args=["new"])
    assert client.get(url).status_code == 404
    obj.active = True
    obj.save()
    assert client.get(url).status_code == 200
    p, _ = make_product(root, "test-item")
    assert [row["product"] for row in client.get(url).context["page"]] == [p]
    assert url.encode() in client.get("/").content
    obj.homepage = False
    obj.navigation = False
    obj.save()
    assert url.encode() not in client.get("/").content
    obj.style = "motion"
    with pytest.raises(ValidationError):
        obj.full_clean()
