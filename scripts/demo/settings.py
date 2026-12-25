"""Loopback rehearsal, excluded from release image."""

import os
from pathlib import Path

from config.settings.base import *  # noqa: F403
from config.settings.base import postgres_config, required_env

if os.environ.get("POSTGRES_HOST") == "showcase-db":
    for name in ("DJANGO_SECRET_KEY", "OTP_DIGEST_SECRET", "POSTGRES_PASSWORD"):
        filename = "database" if name == "POSTGRES_PASSWORD" else name
        os.environ[name] = (Path("/keys") / filename).read_text().strip()
elif os.environ.get("POSTGRES_HOST") != "127.0.0.1":
    raise RuntimeError("Dedicated demo storage required")
if os.environ.get("POSTGRES_DB") != "awim_demo":
    raise RuntimeError("Dedicated demo storage required")
SECRET_KEY = required_env("DJANGO_SECRET_KEY")
OTP_DIGEST_SECRET = required_env("OTP_DIGEST_SECRET")
DATABASES = postgres_config(allow_test_review_payments=True)
MEDIA_ROOT = Path(required_env("AWIM_DEMO_ROOT")) / "media"
ALLOWED_HOSTS = ["127.0.0.1"]
DEBUG = True
SMS_MODE = "console"
OTP_CONSOLE_SMS = True
PAYMENT_MODE = "mock"
PAYMENT_ALLOW_MOCK = True
TOROB_MODE = "local"

# Opt in only within this loopback simulator. No request goes to a real gateway.
MOCK_PAYMENT_REQUEST_TIMEOUT = os.environ.get("AWIMSHOP_DEMO_TIMEOUT") == "1"
