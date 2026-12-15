from html.parser import HTMLParser

import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.urls import reverse


@pytest.mark.django_db
def test_home_renders_persian_rtl(client):
    response = client.get(reverse("home"))
    assert response.status_code == 200
    root = {}

    class RootParser(HTMLParser):
        def handle_starttag(self, tag, attrs):
            if tag == "html":
                root.update(attrs)

    RootParser().feed(response.content.decode())
    assert root["lang"] == "fa"
    assert root["dir"] == "rtl"
    assert "data-awim" in root


@pytest.mark.django_db
def test_customer_has_phone_identifier_and_no_password():
    user = get_user_model().objects.create_user("09123456789")
    assert settings.AUTH_USER_MODEL == "accounts.User"
    assert user.mobile == "09123456789"
    assert user.USERNAME_FIELD == "mobile"
    assert not user.has_usable_password()
    assert not user.is_staff
    assert user.mobile_verified_at is None


@pytest.mark.django_db
def test_staff_password_can_open_admin(client):
    user = get_user_model().objects.create_superuser("09123456789", password="local-test-password")
    assert user.is_staff and user.is_superuser
    login = client.post(
        reverse("admin:login"),
        {"username": "09123456789", "password": "local-test-password"},
    )
    assert login.status_code == 302
    response = client.get(reverse("admin:index"))
    assert response.status_code == 200
    html = response.content.decode()
    assert "<title>داشبورد مدیریت | مدیریت پنل ادمین</title>" in html
    assert "<h1>داشبورد مدیریت</h1>" in html
    assert "حساب‌های کاربری" in html
    assert ">کاربران</a>" in html
    assert reverse("admin:accounts_user_changelist") in html


def test_persian_accounts_metadata():
    user_model = get_user_model()
    assert user_model._meta.app_label == "accounts"
    assert user_model._meta.app_config.verbose_name == "حساب‌های کاربری"
    assert user_model._meta.verbose_name == "کاربر"
    assert user_model._meta.verbose_name_plural == "کاربران"


@pytest.mark.django_db
def test_admin_login_renders_persian_branding_and_rtl(client):
    response = client.get(reverse("admin:login"))
    assert response.status_code == 200
    assert b'<html lang="fa" dir="rtl">' in response.content
    assert response.context["site_title"] == "مدیریت پنل ادمین"
    html = response.content.decode()
    assert "| مدیریت پنل ادمین</title>" in html
    assert 'id="site-name"' in html
    assert ">مدیریت پنل ادمین</a>" in html
    assert 'placeholder="09123456789"' in html


def test_otp_static_asset_served_by_testing_live_server(live_server):
    from pathlib import Path
    from urllib.request import urlopen

    from django.contrib.staticfiles import finders

    with urlopen(live_server.url + "/static/accounts/otp-auto.js?v=2", timeout=10) as response:
        assert response.status == 200
        assert response.headers.get_content_type() in {"text/javascript", "application/javascript"}
        assert response.read() == Path(finders.find("accounts/otp-auto.js")).read_bytes()
