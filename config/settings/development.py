from .base import *  # noqa: F403
from .base import env_list, os, postgres_config, required_env
from .local import load_local_env

load_local_env()
DEBUG = True
SECRET_KEY = required_env("DJANGO_SECRET_KEY")
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,[::1]")
DATABASES = postgres_config()

OTP_CONSOLE_SMS = True
otp_secret = os.environ.get("OTP_DIGEST_SECRET", "")
OTP_DIGEST_SECRET = (
    otp_secret if len(otp_secret) >= 32 and not otp_secret.startswith("replace-") else None
)

CATALOG_DEMO_ENABLED = True
