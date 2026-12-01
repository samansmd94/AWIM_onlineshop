from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F403
from .base import env_list, postgres_config, required_env

SECRET_KEY = required_env("DJANGO_SECRET_KEY")
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS")
if not ALLOWED_HOSTS or "*" in ALLOWED_HOSTS:
    raise ImproperlyConfigured("Set explicit production hosts in DJANGO_ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS")
DATABASES = postgres_config()
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

OTP_DIGEST_SECRET = required_env("OTP_DIGEST_SECRET")
if (
    len(OTP_DIGEST_SECRET) < 32
    or OTP_DIGEST_SECRET != OTP_DIGEST_SECRET.strip()
    or OTP_DIGEST_SECRET == SECRET_KEY
    or OTP_DIGEST_SECRET.startswith("replace-")
):
    raise ImproperlyConfigured("Set a distinct, randomly generated OTP_DIGEST_SECRET")
