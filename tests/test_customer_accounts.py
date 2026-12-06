from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

import pytest
from django.conf import settings
from django.core.management import call_command
from django.db import close_old_connections, connection
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.accounts import address_service, otp
from apps.accounts.forms import AddressForm
from apps.accounts.models import Address, OtpChallenge, OtpFailure, User
from apps.accounts.session import CUSTOMER_BACKEND, SESSION_CONTEXT, CustomerPrincipal
from apps.notifications import sms
from apps.shipping.models import City, Province

MOBILE = "09123456789"


@pytest.fixture
def delivery(settings, monkeypatch):
    settings.DEBUG = True
    settings.OTP_CONSOLE_SMS = True
    sent = []
    monkeypatch.setattr(sms, "send_otp", lambda mobile, code: sent.append((mobile, code)))
    return sent


@pytest.mark.django_db
def test_customer_sign_in_csrf_session_binding_and_safe_redirect(client, delivery):
    sign_in = reverse("accounts:sign_in")
    verify = reverse("accounts:verify")
    assert Client(enforce_csrf_checks=True).post(sign_in, {"mobile": MOBILE}).status_code == 403
    response = client.post(sign_in, {"mobile": "۰۹۱۲۳۴۵۶۷۸۹", "next": "//example.org"})
    assert response.url == verify
    assert not User.objects.exists()
    mobile, code = delivery[-1]
    challenge = OtpChallenge.objects.get()
    assert mobile == MOBILE
    assert challenge.digest != code
    assert Client().post(verify, {"code": code}).url == sign_in
    assert MOBILE.encode() not in client.get(verify).content

    client.session.save()
    old_session = client.session.session_key
    persian_code = code.translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))
    assert client.post(verify, {"code": persian_code}).url == reverse("home")
    user = User.objects.get()
    assert user.mobile_verified_at and not user.has_usable_password()
    assert client.session.session_key != old_session
    assert otp.verify(challenge.id, MOBILE, code) is None
    assert client.get(reverse("accounts:sign_out")).status_code == 405
    assert client.post(reverse("accounts:sign_out")).url == reverse("home")
    assert "_auth_user_id" not in client.session


@pytest.mark.django_db
def test_otp_does_not_authenticate_inactive_accounts(delivery):
    user = User.objects.create_user(MOBILE, is_active=False)
    challenge = otp.issue(MOBILE, "network")
    assert otp.verify(challenge.id, MOBILE, delivery[-1][1]) is None
    user.refresh_from_db()
    assert user.mobile_verified_at is None


@pytest.mark.django_db
def test_resend_cooldown_old_code_and_failure_budget(delivery, settings):
    settings.OTP_MOBILE_FAILURE_LIMIT = 2
    first = otp.issue(MOBILE, "network")
    first_code = delivery[-1][1]
    invalid = str((int(first_code) + 1) % 100000).zfill(5)
    assert otp.verify(first.id, MOBILE, invalid) is None
    with pytest.raises(otp.SendLimited):
        otp.issue(MOBILE, "network", first.id)
    OtpChallenge.objects.filter(pk=first.pk).update(
        created_at=timezone.now() - timedelta(seconds=61)
    )
    second = otp.issue(MOBILE, "network", first.id)
    assert otp.verify(first.id, MOBILE, first_code) is None
    code = delivery[-1][1]
    invalid = str((int(code) + 1) % 100000).zfill(5)
    assert otp.verify(second.id, MOBILE, invalid) is None
    assert otp.verify(second.id, MOBILE, code) is None


@pytest.mark.django_db
def test_mobile_and_network_send_limits(delivery, settings):
    settings.OTP_MOBILE_SEND_LIMIT = 1
    settings.OTP_NETWORK_SEND_LIMIT = 1
    otp.issue(MOBILE, "network")
    OtpChallenge.objects.update(created_at=timezone.now() - timedelta(seconds=61))
    with pytest.raises(otp.SendLimited):
        otp.issue(MOBILE, "other")
    with pytest.raises(otp.SendLimited):
        otp.issue("09912345678", "network")
    assert len(delivery) == 1


@pytest.mark.django_db
@pytest.mark.parametrize("stop", ["expired", "attempts"])
def test_challenge_expiry_and_attempts(delivery, settings, stop):
    challenge = otp.issue(MOBILE, "network")
    values = (
        {"expires_at": timezone.now()}
        if stop == "expired"
        else {"attempts": settings.OTP_CHALLENGE_ATTEMPTS}
    )
    OtpChallenge.objects.filter(pk=challenge.pk).update(**values)
    assert otp.verify(challenge.id, MOBILE, delivery[-1][1]) is None
    assert not User.objects.exists()


@pytest.mark.django_db(transaction=True)
def test_concurrent_verification_consumes_challenge_once(delivery):
    assert connection.vendor == "postgresql"
    challenge = otp.issue(MOBILE, "network")
    code = delivery[-1][1]
    barrier = Barrier(2, timeout=5)

    def verify():
        close_old_connections()
        try:
            barrier.wait()
            return otp.verify(challenge.id, MOBILE, code) is not None
        finally:
            connection.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: verify(), range(2)))
    assert sorted(results) == [False, True]
    challenge.refresh_from_db()
    assert challenge.closed and challenge.consumed_at is not None
    assert User.objects.count() == 1


def test_console_sms_fails_closed_outside_development(settings, capsys):
    settings.DEBUG = False
    settings.OTP_CONSOLE_SMS = True
    with pytest.raises(sms.SmsUnavailable):
        sms.send_otp(MOBILE, "12345")
    assert not capsys.readouterr().out


@pytest.mark.django_db
def test_profile_address_ownership_defaults_and_normalization(client):
    user = User.objects.create_user(MOBILE, mobile_verified_at=timezone.now())
    other = User.objects.create_user("09987654321", mobile_verified_at=timezone.now())
    province = Province.objects.create(name="کردستان")
    city = City.objects.create(province=province, name="سقز")
    new = reverse("accounts:address_new")
    data = {
        "recipient": "نام گیرنده",
        "mobile": "۰۹۱۲۳۴۵۶۷۸۹",
        "province": province.pk,
        "city": city.pk,
        "postal_code": "۱۲۳۴۵۶۷۸۹۰",
        "street": "نشانی نمونه",
    }
    assert client.get(new).status_code == 302
    force_customer(client, user)
    assert (
        client.post(
            reverse("accounts:profile"), {"first_name": "سامان", "mobile": other.mobile}
        ).status_code
        == 302
    )
    user.refresh_from_db()
    assert (user.first_name, user.mobile) == ("سامان", MOBILE)
    assert client.post(new, data).status_code == 302
    first = Address.objects.get()
    assert (first.mobile, first.postal_code, first.is_default) == (MOBILE, "1234567890", True)
    assert client.post(new, {**data, "is_default": "on"}).status_code == 302
    second = Address.objects.get(is_default=True)
    assert first.pk != second.pk
    delete = reverse("accounts:address_delete", args=[second.pk])
    edit = reverse("accounts:address_edit", args=[second.pk])
    force_customer(client, other)
    assert client.post(edit, data).status_code == 404
    assert client.post(delete).status_code == 404
    force_customer(client, user)
    assert client.get(delete).status_code == 200
    assert Address.objects.filter(pk=second.pk).exists()
    assert client.post(delete).status_code == 302
    first.refresh_from_db()
    assert first.is_default


def force_customer(client, user):
    client.force_login(user, backend=CUSTOMER_BACKEND)
    session = client.session
    session[SESSION_CONTEXT] = "customer"
    session.save()


def csrf(client, url):
    return str(client.get(url).context["csrf_token"])


@pytest.mark.django_db
@pytest.mark.parametrize("superuser", [True, False])
def test_staff_password_and_otp_sessions_coexist(delivery, superuser):
    password = "staff-test-password"
    user = User.objects.create_user(MOBILE, password, is_staff=True, is_superuser=superuser)
    client = Client(enforce_csrf_checks=True)
    admin_login = reverse("admin:login")
    admin_index = reverse("admin:index")
    admin_logout = reverse("admin:logout")
    sign_in = reverse("accounts:sign_in")
    verify = reverse("accounts:verify")
    profile = reverse("accounts:profile")
    sign_out = reverse("accounts:sign_out")
    credentials = {"username": MOBILE, "password": password}
    admin_token = csrf(client, admin_login)
    admin_before = client.cookies[settings.ADMIN_SESSION_COOKIE_NAME].value
    customer_token = csrf(client, sign_in)
    customer_before = client.cookies[settings.SESSION_COOKIE_NAME].value

    assert (
        client.post(admin_login, {**credentials, "csrfmiddlewaretoken": customer_token}).status_code
        == 403
    )
    response = client.post(admin_login, {**credentials, "csrfmiddlewaretoken": admin_token})
    assert response.status_code == 302
    assert response.cookies[settings.ADMIN_SESSION_COOKIE_NAME]["path"] == admin_index
    admin_after = client.cookies[settings.ADMIN_SESSION_COOKIE_NAME].value
    assert admin_before != admin_after
    assert client.cookies[settings.SESSION_COOKIE_NAME].value == customer_before
    assert client.get(profile).status_code == 302
    admin_token = csrf(client, admin_index)

    assert (
        client.post(sign_in, {"mobile": MOBILE, "csrfmiddlewaretoken": admin_token}).status_code
        == 403
    )
    assert (
        client.post(
            sign_in,
            {"mobile": MOBILE, "csrfmiddlewaretoken": customer_token, "next": profile},
        ).url
        == verify
    )
    assert (
        client.post(
            verify,
            {"code": delivery[-1][1], "csrfmiddlewaretoken": csrf(client, verify)},
        ).url
        == profile
    )
    customer_after = client.cookies[settings.SESSION_COOKIE_NAME].value
    assert customer_before != customer_after
    assert client.cookies[settings.ADMIN_SESSION_COOKIE_NAME].value == admin_after

    principal = client.get(profile).wsgi_request.user
    assert principal.pk == user.pk
    assert not principal.is_staff and not principal.is_superuser
    assert not principal.has_perm("accounts.change_user")
    assert not principal.has_module_perms("accounts")
    assert not principal.get_all_permissions()
    user.refresh_from_db()
    assert user.is_staff and user.is_superuser == superuser and user.check_password(password)
    assert user.mobile_verified_at and User.objects.count() == 1

    assert (
        client.post(
            admin_logout, {"csrfmiddlewaretoken": admin_token, "next": admin_login}
        ).status_code
        == 302
    )
    assert client.get(profile).status_code == 200
    assert client.get(admin_index).status_code == 302

    # A copied customer ID is rejected even when supplied under the admin cookie name.
    client.cookies[settings.ADMIN_SESSION_COOKIE_NAME] = customer_after
    assert client.get(admin_index).status_code == 302
    admin_token = csrf(client, admin_login)
    assert (
        client.post(admin_login, {**credentials, "csrfmiddlewaretoken": admin_token}).status_code
        == 302
    )
    assert client.cookies[settings.SESSION_COOKIE_NAME].value == customer_after
    assert client.post(sign_out, {"csrfmiddlewaretoken": csrf(client, profile)}).status_code == 302
    assert client.get(admin_index).status_code == 200
    assert client.get(profile).status_code == 302


@pytest.mark.django_db
def test_geography_filters_empty_results_and_edit_validation(client):
    user = User.objects.create_user(MOBILE, mobile_verified_at=timezone.now())
    force_customer(client, user)
    new = reverse("accounts:address_new")
    assert "هنوز هیچ استان فعالی" in client.get(new).content.decode()
    province = Province.objects.create(name="کردستان")
    other = Province.objects.create(name="تهران")
    empty = Province.objects.create(name="استان آزمایشی")
    disabled = Province.objects.create(name="استان غیرفعال", is_active=False)
    city = City.objects.create(province=province, name="سقز")
    other_city = City.objects.create(province=other, name="تهران")
    City.objects.create(province=province, name="شهر غیرفعال", is_active=False)
    assert "استان غیرفعال" not in client.get(new).content.decode()
    assert "استان" in client.get(new).content.decode()
    assert client.get(reverse("accounts:cities", args=[province.pk])).json() == {
        "cities": [{"id": city.pk, "name": city.name}]
    }
    assert client.get(reverse("accounts:cities", args=[empty.pk])).json() == {"cities": []}
    assert client.get(reverse("accounts:cities", args=[disabled.pk])).status_code == 404
    response = client.post(new, {"province": province.pk, "recipient": "نام", "refresh_cities": 1})
    assert response.context["form"]["recipient"].value() == "نام"
    assert list(response.context["form"].fields["city"].queryset) == [city]
    data = {
        "province": province.pk,
        "city": city.pk,
        "street": "آدرس",
        "mobile": MOBILE,
        "postal_code": "1234567890",
        "recipient": "گیرنده",
    }
    assert "city" in client.post(new, {**data, "city": other_city.pk}).context["form"].errors
    invalid = client.post(new, {**data, "recipient": ""}).context["form"]
    assert str(invalid["city"].value()) == str(city.pk)
    assert client.post(new, data).status_code == 302
    address = Address.objects.get()
    form = client.get(reverse("accounts:address_edit", args=[address.pk])).context["form"]
    assert (form["province"].value(), form["city"].value()) == (province.pk, city.pk)


@pytest.mark.django_db
def test_failed_sms_closes_challenge_without_creating_user(delivery, monkeypatch):
    attempted = []

    def fail(mobile, code):
        attempted.append(code)
        raise sms.SmsUnavailable

    monkeypatch.setattr(sms, "send_otp", fail)
    with pytest.raises(sms.SmsUnavailable):
        otp.issue(MOBILE, "network")
    challenge = OtpChallenge.objects.get()
    assert challenge.closed
    assert otp.verify(challenge.id, MOBILE, attempted[0]) is None
    assert not User.objects.exists()
    with pytest.raises(otp.SendLimited):
        otp.issue(MOBILE, "network")


def concurrent(first, second):
    assert connection.vendor == "postgresql"
    barrier = Barrier(2, timeout=5)

    def invoke(function):
        close_old_connections()
        try:
            barrier.wait()
            return function()
        finally:
            connection.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        return list(pool.map(invoke, (first, second)))


@pytest.mark.django_db(transaction=True)
def test_concurrent_distinct_challenges_provision_one_account(delivery, settings):
    settings.OTP_RESEND_SECONDS = 0
    first = otp.issue(MOBILE, "network")
    second = otp.issue(MOBILE, "network")
    results = concurrent(
        lambda: otp.verify(first.pk, MOBILE, delivery[0][1]),
        lambda: otp.verify(second.pk, MOBILE, delivery[1][1]),
    )
    assert [user.pk for user in results] == [User.objects.get().pk] * 2


@pytest.mark.django_db(transaction=True)
def test_concurrent_network_rate_limit_counts_both_mobiles(delivery, settings):
    settings.OTP_NETWORK_SEND_LIMIT = 1

    def send(mobile):
        try:
            otp.issue(mobile, "network")
        except otp.SendLimited:
            return False
        return True

    assert sorted(concurrent(lambda: send(MOBILE), lambda: send("09987654321"))) == [False, True]
    assert len(delivery) == 1


@pytest.mark.django_db(transaction=True)
def test_concurrent_default_address_updates():
    user = User.objects.create_user(MOBILE)
    province = Province.objects.create(name="کردستان")
    city = City.objects.create(province=province, name="سقز")
    data = {
        "province": province.pk,
        "city": city.pk,
        "street": "آدرس",
        "mobile": MOBILE,
        "postal_code": "1234567890",
        "recipient": "گیرنده",
        "is_default": "on",
    }

    def save():
        form = AddressForm(data)
        assert form.is_valid(), form.errors
        return address_service.save_address(user, form).pk

    assert len(set(concurrent(save, save))) == 2
    assert Address.objects.filter(owner=user, is_default=True).count() == 1


@pytest.mark.django_db
def test_cleanup_preserves_active_challenges_and_current_failures(delivery):
    active = otp.issue(MOBILE, "network")
    old_mobile = "09987654321"
    expired = otp.issue(old_mobile, "network")
    old = timezone.now() - timedelta(days=8)
    OtpChallenge.objects.filter(pk=expired.pk).update(created_at=old, expires_at=old)
    OtpFailure.objects.create(mobile=old_mobile, created_at=old)
    OtpFailure.objects.create(mobile=MOBILE, created_at=timezone.now())
    call_command("cleanup_otp", dry_run=True)
    assert OtpChallenge.objects.count() == OtpFailure.objects.count() == 2
    call_command("cleanup_otp")
    assert OtpChallenge.objects.get().pk == active.pk
    assert OtpFailure.objects.get().mobile == MOBILE


@pytest.mark.parametrize(
    ("target", "expected"),
    [
        (None, "/"),
        ("//example.org/path", "/"),
        ("https://example.org/path", "/"),
        ("/admin/", "/"),
        ("/account/verify/", "/"),
        ("/account/addresses/?source=cart", "/account/addresses/?source=cart"),
    ],
)
def test_safe_storefront_next(target, expected):
    from apps.accounts.views import safe_next

    assert safe_next(target) == expected


def test_customer_principal_is_permissionless_for_superuser_identity():
    identity = User(pk=4, mobile=MOBILE, is_staff=True, is_superuser=True)
    principal = CustomerPrincipal(identity)
    assert principal.pk == identity.pk and principal.is_authenticated
    assert not principal.is_staff and not principal.is_superuser
    assert not principal.get_all_permissions()
    assert not principal.has_perm("accounts.change_user")
    assert not principal.has_module_perms("accounts")
    assert identity.is_staff and identity.is_superuser


def test_digest_uses_dedicated_secret(settings):
    settings.OTP_DIGEST_SECRET = "first-test-key"
    first = otp.code_digest("challenge", "12345")
    settings.OTP_DIGEST_SECRET = "second-test-key"
    assert otp.code_digest("challenge", "12345") != first
    assert "12345" != first


@pytest.mark.django_db
@pytest.mark.parametrize("role", ["customer", "staff", "superuser"])
def test_consumption_allows_immediate_reauthentication(client, delivery, role):
    user = User.objects.create_user(
        MOBILE, is_staff=role != "customer", is_superuser=role == "superuser"
    )
    sign_in = reverse("accounts:sign_in")
    verify = reverse("accounts:verify")
    for _ in range(2):
        assert client.post(sign_in, {"mobile": MOBILE}).url == verify
        assert client.post(verify, {"code": delivery[-1][1]}).url == reverse("home")
        assert client.session["_auth_user_id"] == str(user.pk)
        assert client.get(reverse("admin:index")).status_code == 302
        assert client.post(reverse("accounts:sign_out")).status_code == 302
    assert OtpChallenge.objects.filter(closed=True, consumed_at__isnull=False).count() == 2
    for challenge, (_, code) in zip(
        OtpChallenge.objects.order_by("created_at"), delivery, strict=True
    ):
        assert otp.verify(challenge.pk, MOBILE, code) is None


@pytest.mark.django_db
@pytest.mark.parametrize("limit", ["OTP_MOBILE_SEND_LIMIT", "OTP_NETWORK_SEND_LIMIT"])
def test_logout_preserves_hourly_send_limits(client, delivery, settings, limit):
    setattr(settings, limit, 1)
    sign_in = reverse("accounts:sign_in")
    verify = reverse("accounts:verify")
    client.post(sign_in, {"mobile": MOBILE})
    assert client.post(verify, {"code": delivery[-1][1]}).status_code == 302
    client.post(reverse("accounts:sign_out"))
    response = client.post(sign_in, {"mobile": MOBILE})
    assert "درخواست رمز موقتاً محدود شده است" in response.content.decode()
    assert len(delivery) == 1


@pytest.mark.django_db
def test_incomplete_cooldown_and_read_only_diagnostics(client, delivery, monkeypatch, capsys):
    sign_in = reverse("accounts:sign_in")
    assert client.post(sign_in, {"mobile": MOBILE}).status_code == 302
    response = Client().post(sign_in, {"mobile": MOBILE})
    assert "ارسال دوباره رمز تا" in response.content.decode()
    challenge = OtpChallenge.objects.get()
    monkeypatch.setattr("apps.accounts.management.commands.otp_status.getpass", lambda _: MOBILE)
    call_command("otp_status", remote_address="127.0.0.1")
    out = capsys.readouterr().out
    assert "mobile_requests: 1" in out and "network_requests: 1" in out
    assert "latest_closed: False, consumed: False" in out
    assert MOBILE not in out and challenge.digest not in out and str(challenge.pk) not in out
    assert len(delivery) == 1 and not User.objects.exists()
    assert OtpChallenge.objects.get().consumed_at is None


@pytest.mark.django_db
def test_retry_time_and_legacy_closed_challenge(delivery, settings):
    settings.OTP_NETWORK_SEND_LIMIT = 1
    challenge = otp.issue(MOBILE, "network")
    now = timezone.now()
    OtpChallenge.objects.filter(pk=challenge.pk).update(
        closed=True, created_at=now - timedelta(seconds=30)
    )
    status = otp.request_status(MOBILE, "network", now)
    assert status["cooldown_seconds"] == 30
    assert status["network_wait_seconds"] == 3570
    with pytest.raises(otp.SendLimited) as error:
        otp.issue(MOBILE, "network")
    assert not error.value.cooldown_only and error.value.retry_after > 3500


@pytest.mark.parametrize("code", ["0123456789", "۰۱۲۳۴۵۶۷۸۹", "٠١٢٣٤٥٦٧٨٩"])
def test_postal_code_normalization(code):
    form = AddressForm({"postal_code": code})
    form.full_clean()
    assert form.cleaned_data["postal_code"] == "0123456789"


@pytest.mark.parametrize(
    "code", ["", "123", "01234567890", "01234A6789", "0123-56789", " 0123456789", "01234 6789"]
)
def test_invalid_postal_codes(code):
    form = AddressForm({"postal_code": code})
    assert not form.is_valid()
    assert "کد پستی" in form.errors["postal_code"][0]


@pytest.mark.django_db
def test_postal_code_create_edit_and_city_fallback(client):
    user = User.objects.create_user(MOBILE, mobile_verified_at=timezone.now())
    force_customer(client, user)
    province = Province.objects.create(name="کردستان")
    city = City.objects.create(province=province, name="سقز")
    new = reverse("accounts:address_new")
    data = {
        "province": province.pk,
        "city": city.pk,
        "recipient": "گیرنده",
        "mobile": MOBILE,
        "street": "نشانی نمونه",
        "postal_code": "۰۱۲۳۴۵۶۷۸۹",
    }
    html = client.get(new).content.decode()
    assert "نمایش شهرهای استان" in html
    assert html.index('class="account-primary" type="submit"') < html.index("data-city-recovery")
    assert 'name="refresh_cities" value="1" formnovalidate type="submit"' in html
    assert client.post(new, data).status_code == 302
    address = Address.objects.get()
    assert address.postal_code == "0123456789"
    edit = reverse("accounts:address_edit", args=[address.pk])
    response = client.post(edit, {**data, "postal_code": " 0123456789"})
    assert "postal_code" in response.context["form"].errors
    address.refresh_from_db()
    assert address.postal_code == "0123456789"
    assert client.post(edit, {**data, "postal_code": "٠٠١٢٣٤٥٦٧٨"}).status_code == 302
    address.refresh_from_db()
    assert address.postal_code == "0012345678"


@pytest.mark.django_db
def test_logout_confirmation_and_one_time_message_preserve_admin(client):
    from django.contrib.messages import INFO
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages.storage.cookie import MessageEncoder
    from django.contrib.sessions.backends.db import SessionStore

    user = User.objects.create_superuser(
        MOBILE, password="staff-test-password", mobile_verified_at=timezone.now()
    )
    admin_login = reverse("admin:login")
    assert (
        client.post(
            admin_login, {"username": MOBILE, "password": "staff-test-password"}
        ).status_code
        == 302
    )
    admin_cookie = client.cookies[settings.ADMIN_SESSION_COOKIE_NAME].value
    admin_session = SessionStore(admin_cookie)
    admin_session["_messages"] = MessageEncoder().encode([Message(INFO, "پیام مدیریت")])
    admin_session.save()
    force_customer(client, user)
    client.handler.enforce_csrf_checks = True
    confirm = client.get(reverse("accounts:confirm_sign_out"))
    assert confirm.status_code == 200 and b"data-confirm-cancel" in confirm.content
    assert client.get(reverse("accounts:dashboard")).status_code == 200
    logout_url = reverse("accounts:sign_out")
    assert client.post(logout_url).status_code == 403
    assert "_auth_user_id" in client.session
    response = client.post(
        logout_url, {"csrfmiddlewaretoken": str(confirm.context["csrf_token"])}, follow=True
    )
    message = "با موفقیت از حساب کاربری خارج شدید."
    assert response.content.decode().count(message) == 1
    assert "پیام مدیریت" not in response.content.decode()
    assert message not in client.get(reverse("home")).content.decode()
    assert client.cookies[settings.ADMIN_SESSION_COOKIE_NAME].value == admin_cookie
    assert "پیام مدیریت" in client.get(reverse("admin:index")).content.decode()


def test_toasts_escape_message_marked_safe():
    from django.contrib.messages import ERROR
    from django.contrib.messages.storage.base import Message
    from django.template.loader import render_to_string
    from django.utils.safestring import mark_safe

    html = render_to_string(
        "components/toasts.html",
        {
            "messages": [Message(ERROR, mark_safe("<script>bad</script>"))],
        },
    )
    assert "<script>" not in html and "&lt;script&gt;" in html
    assert 'role="alert"' in html


@pytest.mark.django_db
@pytest.mark.parametrize("digits", ["01234", "۰۱۲۳۴", "٠١٢٣٤"])
def test_enhanced_otp_with_leading_zero(client, delivery, monkeypatch, digits):
    from apps.accounts import otp

    monkeypatch.setattr(otp.secrets, "randbelow", lambda limit: 1234)
    client.post(reverse("accounts:sign_in"), {"mobile": MOBILE})
    # Use the actual delivered code if the generator implementation differs.
    assert delivery[-1][1] == "01234"
    response = client.post(reverse("accounts:verify"), {"code": digits}, HTTP_X_OTP_ENHANCEMENT="1")
    assert response.json()["redirect"] == reverse("home")
    assert client.get(reverse("accounts:verify")).url == reverse("accounts:dashboard")
    assert b"logout-button" in client.get(reverse("accounts:dashboard")).content
