from django.conf import settings
from django.template.loader import get_template
from django.test import RequestFactory
from django.utils import translation
from django.views.i18n import JavaScriptCatalog

from apps.reviews.forms import ReviewForm
from apps.reviews.models import ReviewModerationHistory, ReviewReply


def test_catalogs_use_persian_by_default_and_support_controlled_english():
    assert settings.LANGUAGE_CODE == "fa"
    assert "django.middleware.locale.LocaleMiddleware" not in settings.MIDDLEWARE
    with translation.override("fa"):
        assert translation.gettext("Access denied") == "دسترسی مجاز نیست"
        assert str(ReviewModerationHistory._meta.verbose_name_plural) == "سوابق بررسی"
        assert "عملیات نامشخص" in str(ReviewModerationHistory())
        assert "پاسخ مدیریت" in str(ReviewReply())
        assert str(ReviewForm.base_fields["rating"].choices[0][1]) == "1 ستاره"
    with translation.override("en"):
        assert translation.gettext("Access denied") == "Access denied"
        assert str(ReviewModerationHistory._meta.verbose_name_plural) == "Moderation records"
        assert "Unknown action" in str(ReviewModerationHistory())
        assert "Management reply" in str(ReviewReply())
        assert str(ReviewForm.base_fields["rating"].choices[0][1]) == "1 star"


def test_javascript_catalog_and_template_compilation():
    for name in ("base.html", "components/header.html", "components/footer.html", "403.html"):
        get_template(name)
    request = RequestFactory().get("/translations/javascript/", HTTP_ACCEPT_LANGUAGE="en")
    with translation.override("fa"):
        response = JavaScriptCatalog.as_view()(request)
        assert response.status_code == 200
        assert b"Recent searches" in response.content
        assert b"\\u062c\\u0633\\u062a\\u062c\\u0648" in response.content


def test_explicit_language_selection_and_catalog(client, db):
    response = client.get("/translations/javascript/", HTTP_ACCEPT_LANGUAGE="en")
    assert response["Content-Language"] == "fa"
    assert b"Recent searches" in response.content
    assert b"\\u062c\\u0633\\u062a\\u062c\\u0648" in response.content
    response = client.post("/translations/language/", {"language": "en", "next": "/"})
    assert response.status_code == 302
    assert response.cookies[settings.LANGUAGE_COOKIE_NAME].value == "en"
    response = client.get("/translations/javascript/")
    assert response["Content-Language"] == "en"
    assert "Cookie" in response["Vary"]
    assert b"\\u062c\\u0633\\u062a\\u062c\\u0648" not in response.content
    assert client.get("/admin/login/")["Content-Language"] == "fa"
    response = client.post(
        "/translations/language/", {"language": "fa", "next": "https://evil.example/"}
    )
    assert response["Location"] == "/"
    assert client.post("/translations/language/", {"language": "de"}).status_code == 400
    assert client.get("/translations/language/").status_code == 405


def test_formatted_translations_and_pluralization():
    from django.template import Context, Template

    template = Template(
        "{% load i18n %}{% blocktranslate with price=price %}"
        "{{ price }} Toman{% endblocktranslate %}"
    )
    with translation.override("fa"):
        assert template.render(Context({"price": "۱۲۳"})) == "۱۲۳ تومان"
        assert translation.ngettext("{rating} star", "{rating} stars", 2).format(rating=2) == (
            "2 ستاره"
        )
        assert translation.gettext("Add %(name)s") % {"name": "محصول"} == "افزودن محصول"
    with translation.override("en"):
        assert template.render(Context({"price": "۱۲۳"})) == "۱۲۳ Toman"
        assert translation.ngettext("{rating} star", "{rating} stars", 1).format(rating=1) == (
            "1 star"
        )
        assert translation.ngettext("{rating} star", "{rating} stars", 2).format(rating=2) == (
            "2 stars"
        )


def test_language_number_and_date_presentation():
    from datetime import UTC, datetime

    from apps.catalog.templatetags.storefront import toman
    from apps.orders.dates import jalali_datetime

    date = datetime(2026, 12, 19, 10, tzinfo=UTC)
    with translation.override("en"):
        assert toman(12345) == "12,345"
        assert jalali_datetime(date) == "2026/12/19 13:30"
    with translation.override("fa"):
        assert toman(12345) == "۱۲٬۳۴۵"
        assert jalali_datetime(date).startswith("۱۴۰۵/")


def test_language_switch_csrf_required(db):
    from django.test import Client

    client = Client(enforce_csrf_checks=True)
    assert client.post("/translations/language/", {"language": "en"}).status_code == 403


def test_localized_brand_and_department_navigation(client, db):
    from django.urls import reverse

    from apps.catalog.department_stories import STORIES

    for language, home in (("fa", "خانه"), ("en", "Home")):
        client.post(reverse("storefront-language"), {"language": language, "next": "/"})
        response = client.get(reverse("home"))
        assert f"horizontal-{language}-dark.svg" in response.content.decode()
        assert (
            f'data-hero-choice="brand" aria-current="true">{home}</a>' in response.content.decode()
        )
        for key, story in STORIES.items():
            response = client.get(reverse("catalog:department", args=[key]))
            assert response.status_code == 200
            assert f"horizontal-{language}-dark.svg" in response.content.decode()
            assert f'<a href="/">{home}</a> / ' in response.content.decode()
            with translation.override(language):
                assert str(story.description) in response.content.decode()
