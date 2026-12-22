from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F403
from .base import env_list, os, postgres_config, required_env
from .sms import sms_config

SECRET_KEY = required_env("DJANGO_SECRET_KEY")
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS")
if not ALLOWED_HOSTS or "*" in ALLOWED_HOSTS:
    raise ImproperlyConfigured("Set explicit production hosts in DJANGO_ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS")
DATABASES = postgres_config()
SECURE_SSL_REDIRECT = True
globals().update(sms_config())
# Enable only in the isolated Unix-socket reverse-proxy deployment.
if os.environ.get("DJANGO_TRUST_UNIX_PROXY") == "1":
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    OTP_TRUST_UNIX_PROXY = True
STATIC_ROOT = Path(os.environ.get("DJANGO_STATIC_ROOT", "/app/staticfiles"))
MEDIA_ROOT = Path(os.environ.get("DJANGO_MEDIA_ROOT", "/app/media"))
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
LANGUAGE_COOKIE_SECURE = True

OTP_DIGEST_SECRET = required_env("OTP_DIGEST_SECRET")
if (
    len(OTP_DIGEST_SECRET) < 32
    or OTP_DIGEST_SECRET != OTP_DIGEST_SECRET.strip()
    or OTP_DIGEST_SECRET == SECRET_KEY
    or OTP_DIGEST_SECRET.startswith("replace-")
):
    raise ImproperlyConfigured("Set a distinct, randomly generated OTP_DIGEST_SECRET")


try:
    SECURE_HSTS_SECONDS = int(os.environ.get("DJANGO_HSTS_SECONDS", "0"))
except ValueError as exc:
    raise ImproperlyConfigured("DJANGO_HSTS_SECONDS must be an integer") from exc
if not 0 <= SECURE_HSTS_SECONDS <= 63072000:
    raise ImproperlyConfigured("DJANGO_HSTS_SECONDS outside permitted range")

from config.seo import public_origin  # noqa: E402

PUBLIC_SITE_ORIGIN = public_origin(os.environ.get("PUBLIC_SITE_ORIGIN", ""))
PUBLIC_INDEXING_ENABLED = os.environ.get("PUBLIC_INDEXING_ENABLED") == "1"
if PUBLIC_INDEXING_ENABLED and not PUBLIC_SITE_ORIGIN:
    raise ImproperlyConfigured("Configure PUBLIC_SITE_ORIGIN before enabling indexing")

from .payment import production_payment_config  # noqa: E402

globals().update(production_payment_config())


def ZARINPAL_TRANSPORT(*args, **kwargs):
    from apps.payments.transport import production_transport

    return production_transport(*args, **kwargs)


MIDDLEWARE = ["config.operations.request_events", *MIDDLEWARE]  # noqa: F405
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "safe": {"()": "config.operations.SafeFormatter"},
        "events": {"()": "config.operations.EventFormatter"},
    },
    "handlers": {
        name: {"class": "logging.StreamHandler", "formatter": name} for name in ("safe", "events")
    },
    "loggers": {
        "django": {"handlers": ["safe"], "level": "WARNING", "propagate": False},
        "awim.events": {"handlers": ["events"], "level": "INFO", "propagate": False},
    },
}
