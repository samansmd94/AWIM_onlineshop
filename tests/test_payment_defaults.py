import os
import subprocess
import sys

import pytest


@pytest.mark.parametrize(
    "mode,network,expected",
    [
        (None, None, "mock False"),
        ("disabled", "0", "disabled False"),
        ("sandbox", "1", "sandbox True"),
    ],
)
def test_development_defaults(mode, network, expected):
    env = os.environ.copy()
    for key, value in (("PAYMENT_MODE", mode), ("ZARINPAL_NETWORK_ENABLED", network)):
        env.pop(key, None)
        if value is not None:
            env[key] = value
    # Isolate actual defaults from local dotenv values and already imported settings.
    command = (
        "from unittest.mock import patch; "
        "p=patch('config.settings.local.load_local_env'); p.start(); "
        "from config.settings import development as s; "
        "print(s.PAYMENT_MODE, s.ZARINPAL_NETWORK_ENABLED)"
    )
    assert (
        subprocess.check_output([sys.executable, "-c", command], env=env, text=True).strip()
        == expected
    )


def test_production_payment_isolation():
    env = os.environ.copy()
    env.update(
        DJANGO_SECRET_KEY="test-secret",
        OTP_DIGEST_SECRET="x" * 40,
        DJANGO_ALLOWED_HOSTS="example.test",
        POSTGRES_PASSWORD="test-only",
        PAYMENT_MODE="disabled",
        ZARINPAL_NETWORK_ENABLED="0",
    )
    command = (
        "from config.settings import production as s; "
        "print(s.PAYMENT_MODE, s.PAYMENT_ALLOW_MOCK, s.ZARINPAL_NETWORK_ENABLED, "
        "s.DATABASES['default']['OPTIONS']['options'])"
    )
    assert subprocess.check_output([sys.executable, "-c", command], env=env, text=True).strip() == (
        "disabled False False -c green_jewelry.allow_test_review_payments=off"
    )
