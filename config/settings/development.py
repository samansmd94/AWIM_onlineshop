from .base import *  # noqa: F403
from .base import env_list, os, postgres_config, required_env
from .local import load_local_env
from .sms import sms_config

load_local_env()
DEBUG = True
SECRET_KEY = required_env("DJANGO_SECRET_KEY")
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,[::1]")
DATABASES = postgres_config(allow_test_review_payments=True)

globals().update(sms_config(development=True))
otp_secret = os.environ.get("OTP_DIGEST_SECRET", "")
OTP_DIGEST_SECRET = (
    otp_secret if len(otp_secret) >= 32 and not otp_secret.startswith("replace-") else None
)

CATALOG_DEMO_ENABLED = True

PAYMENT_MODE = os.environ.get("PAYMENT_MODE", "mock")
PAYMENT_ALLOW_MOCK = True

ZARINPAL_NETWORK_ENABLED = os.environ.get("ZARINPAL_NETWORK_ENABLED") == "1"
ZARINPAL_MERCHANT_ID = os.environ.get("ZARINPAL_MERCHANT_ID", "")
ZARINPAL_CALLBACK_URL = os.environ.get("ZARINPAL_CALLBACK_URL", "")


def ZARINPAL_TRANSPORT(*args, **kwargs):
    from apps.payments.transport import sandbox_transport

    return sandbox_transport(*args, **kwargs)


AWIM_DEMO_IMPORT_ENABLED = True
