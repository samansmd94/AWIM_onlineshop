import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parents[2]


def env_list(name, default=""):
    return [entry.strip() for entry in os.environ.get(name, default).split(",") if entry.strip()]


def required_env(name):
    value = os.environ.get(name)
    if not value or not value.strip():
        raise ImproperlyConfigured(f"{name} must be configured")
    return value


def postgres_config(*, allow_test_review_payments=False):
    return {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ.get("POSTGRES_DB", "awimshop"),
            "USER": os.environ.get("POSTGRES_USER", "awimshop"),
            "PASSWORD": required_env("POSTGRES_PASSWORD"),
            "HOST": os.environ.get("POSTGRES_HOST", "127.0.0.1"),
            "PORT": os.environ.get("POSTGRES_PORT", "5432"),
            "OPTIONS": {
                "options": "-c green_jewelry.allow_test_review_payments="
                + ("on" if allow_test_review_payments else "off"),
            },
        }
    }


DEBUG = False
INSTALLED_APPS = [
    "apps.catalog.apps.CatalogConfig",
    "apps.store.apps.StoreConfig",
    "apps.cart",
    "apps.orders.apps.OrdersConfig",
    "apps.payments.apps.PaymentsConfig",
    "apps.reviews.apps.ReviewsConfig",
    "apps.wishlist",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "apps.accounts.apps.AccountsConfig",
    "apps.shipping.apps.ShippingConfig",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "config.middleware.PrivateStorefrontMiddleware",
    "apps.accounts.session.ContextSessionMiddleware",
    "config.middleware.StorefrontLanguageMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "apps.accounts.session.CustomerPrincipalMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.cart.context.shopping",
            ],
        },
    }
]
AUTH_USER_MODEL = "accounts.User"
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": f"django.contrib.auth.password_validation.{validator}"}
    for validator in (
        "UserAttributeSimilarityValidator",
        "MinimumLengthValidator",
        "CommonPasswordValidator",
        "NumericPasswordValidator",
    )
]
LANGUAGE_CODE = "fa"
LANGUAGES = [("fa", "Persian"), ("en", "English")]
LANGUAGE_COOKIE_AGE = 365 * 24 * 60 * 60
LANGUAGE_COOKIE_HTTPONLY = True
LANGUAGE_COOKIE_SAMESITE = "Lax"
LOCALE_PATHS = [BASE_DIR / "locale"]
TIME_ZONE = "Asia/Tehran"
USE_I18N = True
USE_TZ = True
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

SMS_MODE = "disabled"
OTP_CONSOLE_SMS = False
KAVENEGAR_API_KEY = ""
KAVENEGAR_OTP_TEMPLATE = ""
KAVENEGAR_NETWORK_ENABLED = False
KAVENEGAR_TIMEOUT_SECONDS = 5
OTP_TRUST_UNIX_PROXY = False
OTP_TTL_SECONDS = 120
OTP_RESEND_SECONDS = 60
OTP_MOBILE_SEND_LIMIT = 5
OTP_NETWORK_SEND_LIMIT = 20
OTP_CHALLENGE_ATTEMPTS = 5
OTP_MOBILE_FAILURE_LIMIT = 10

SESSION_COOKIE_NAME = "awimshop_customer_session"
ADMIN_SESSION_COOKIE_NAME = "awimshop_admin_session"
CSRF_USE_SESSIONS = True
AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "apps.accounts.session.CustomerBackend",
]
OTP_DIGEST_SECRET = None
MESSAGE_STORAGE = "django.contrib.messages.storage.session.SessionStorage"

ORDER_RESERVATION_MINUTES = 20

PAYMENT_MODE = "disabled"
PAYMENT_ALLOW_MOCK = False
MOCK_PAYMENT_REQUEST_TIMEOUT = False

MOCK_PAYMENT_VERIFY_TIMEOUT = False

ZARINPAL_NETWORK_ENABLED = False
ZARINPAL_MERCHANT_ID = ""
ZARINPAL_CALLBACK_URL = ""


def ZARINPAL_TRANSPORT(*args, **kwargs):
    raise OSError("External transactions disabled")


PUBLIC_SITE_ORIGIN = ""
PUBLIC_INDEXING_ENABLED = False

# No public endpoint or live credentials in the pre-hosting package.
TOROB_MODE = os.environ.get("AWIM_TOROB_MODE", "disabled")
if TOROB_MODE not in {"disabled", "local"}:
    raise ImproperlyConfigured("External Torob activation is unavailable")
