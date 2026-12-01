import pytest
from django.conf import settings
from django.contrib.auth import authenticate, get_user_model
from django.contrib.sessions.backends.db import SessionStore
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.urls import reverse

from apps.accounts.admin import AccountCreationForm
from apps.accounts.mobile import normalize_mobile


@pytest.mark.parametrize(
    "value",
    [
        "09123456789",
        "+989123456789",
        "00989123456789",
        "۰۹۱۲۳۴۵۶۷۸۹",
        "+٩٨٩١٢٣٤٥٦٧٨٩",
        " +98 912 345 6789 ",
    ],
)
def test_normalize_mobile(value):
    assert normalize_mobile(value) == "09123456789"


@pytest.mark.parametrize(
    "value",
    [
        None,
        9123456789,
        "",
        "08123456789",
        "0912345678",
        "091234567890",
        "+981123456789",
        "+449123456789",
        "989123456789",
        "0912-3456789",
        "0912\t3456789",
        "09123456789\n",
        "０９１２３４５６７８９",
    ],
)
def test_reject_invalid_mobile(value):
    with pytest.raises(ValidationError, match="شماره موبایل معتبر"):
        normalize_mobile(value)


@pytest.mark.django_db
def test_equivalent_mobile_cannot_create_duplicate():
    users = get_user_model().objects
    user = users.create_user("+۹۸ ۹۱۲۳۴۵۶۷۸۹")
    assert user.mobile == "09123456789"
    with pytest.raises(IntegrityError), transaction.atomic():
        users.create_user("00989123456789")
    assert users.count() == 1


@pytest.mark.django_db
def test_model_validation_normalizes_mobile():
    user = get_user_model()(mobile="00989123456789")
    user.set_unusable_password()
    user.full_clean()
    assert user.mobile == "09123456789"


def test_invalid_mobile_has_model_field_error():
    with pytest.raises(ValidationError) as exc:
        get_user_model()(mobile=9123456789).full_clean()
    assert exc.value.error_dict["mobile"][0].code == "invalid_mobile"


@pytest.mark.django_db
def test_admin_creation_form_detects_equivalent_duplicate():
    get_user_model().objects.create_user("09123456789")
    form = AccountCreationForm(data={"mobile": "+98 9123456789", "usable_password": "false"})
    assert not form.is_valid()
    assert form.has_error("mobile", "unique")
    assert "این شماره موبایل قبلاً ثبت شده است." in form.errors["mobile"]


@pytest.mark.django_db
def test_staff_password_authentication_accepts_equivalent_format(client):
    user = get_user_model().objects.create_superuser(
        "00989123456789", password="staff-test-password"
    )
    assert user.mobile == "09123456789"
    assert authenticate(mobile="invalid", password="staff-test-password") is None
    response = client.post(
        reverse("admin:login"),
        {"username": " +۹۸ ۹۱۲۳۴۵۶۷۸۹ ", "password": "staff-test-password"},
    )
    assert response.status_code == 302
    session = SessionStore(client.cookies[settings.ADMIN_SESSION_COOKIE_NAME].value)
    assert session["_auth_user_id"] == str(user.pk)


@pytest.mark.django_db
def test_database_rejects_noncanonical_mobile():
    with pytest.raises(IntegrityError), transaction.atomic():
        get_user_model().objects.create(mobile="08123456789")
