"""Fail-closed production payment configuration."""

import os
import uuid
from urllib.parse import urlsplit

from django.core.exceptions import ImproperlyConfigured
from django.views.decorators.debug import sensitive_variables


@sensitive_variables()
def production_payment_config():
    mode = os.environ.get("PAYMENT_MODE", "disabled")
    network = os.environ.get("ZARINPAL_NETWORK_ENABLED", "0")
    merchant = os.environ.get("ZARINPAL_MERCHANT_ID", "")
    callback = os.environ.get("ZARINPAL_CALLBACK_URL", "")
    if mode not in {"disabled", "production"} or network not in {"0", "1"}:
        raise ImproperlyConfigured("Invalid production payment configuration")
    if network == "1" and mode != "production":
        raise ImproperlyConfigured("Payment networking requires production mode")
    if mode == "production":
        valid = False
        try:
            parsed = urlsplit(callback)
            valid = (
                str(uuid.UUID(merchant)) == merchant
                and parsed.scheme == "https"
                and bool(parsed.hostname)
                and parsed.username is None
                and parsed.password is None
                and parsed.port in (None, 443)
                and parsed.path == "/payments/callback/"
                and not parsed.query
                and not parsed.fragment
                and not any(c.isspace() or c == chr(92) for c in callback)
            )
        except (ValueError, AttributeError):
            pass
        if not valid:
            raise ImproperlyConfigured("Incomplete or invalid production payment configuration")
    return {
        "PAYMENT_MODE": mode,
        "PAYMENT_ALLOW_MOCK": False,
        "ZARINPAL_NETWORK_ENABLED": network == "1",
        "ZARINPAL_MERCHANT_ID": merchant,
        "ZARINPAL_CALLBACK_URL": callback,
    }
