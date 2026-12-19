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


def test_public_catalog_ignores_language_negotiation(client):
    client.cookies[settings.LANGUAGE_COOKIE_NAME] = "en"
    with translation.override("fa"):
        response = client.get("/translations/javascript/?language=en", HTTP_ACCEPT_LANGUAGE="en")
    assert response.status_code == 200
    assert b"Recent searches" in response.content
    assert b"\\u062c\\u0633\\u062a\\u062c\\u0648" in response.content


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
