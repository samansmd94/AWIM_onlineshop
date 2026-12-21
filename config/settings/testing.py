from .base import *  # noqa: F403
from .base import postgres_config
from .local import load_local_env

load_local_env()
SECRET_KEY = "test-only-green-jewelry-key"
DATABASES = postgres_config(allow_test_review_payments=True)
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

SMS_MODE = "console"
OTP_CONSOLE_SMS = True

PAYMENT_ALLOW_MOCK = True

AWIM_DEMO_IMPORT_ENABLED = True
