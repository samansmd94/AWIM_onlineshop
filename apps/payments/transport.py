"""Restricted payment JSON transport. Never retries or follows redirects."""

import http.client
import json
import ssl

from django.conf import settings
from django.views.decorators.debug import sensitive_variables

from apps.notifications.sms import _invalid_constant, _unique_pairs

HOST = "sandbox.zarinpal.com"
ORIGIN = f"https://{HOST}"
PATHS = frozenset(f"/pg/v4/payment/{op}.json" for op in ("request", "verify", "inquiry"))
MAX_RESPONSE = 65536


@sensitive_variables()
def sandbox_transport(url, payload, *, timeout=10):
    if not (
        settings.PAYMENT_MODE == "sandbox"
        and settings.PAYMENT_ALLOW_MOCK
        and settings.ZARINPAL_NETWORK_ENABLED
    ):
        raise OSError("External transactions disabled")
    return _transport(url, payload, timeout, HOST, "Sandbox")


@sensitive_variables()
def production_transport(url, payload, *, timeout=10):
    if not (
        settings.PAYMENT_MODE == "production"
        and not settings.PAYMENT_ALLOW_MOCK
        and settings.ZARINPAL_NETWORK_ENABLED
    ):
        raise OSError("External transactions disabled")
    return _transport(url, payload, timeout, "payment.zarinpal.com", "Production")


@sensitive_variables()
def _transport(url, payload, timeout, host, label):
    origin = f"https://{host}"
    if url not in {origin + path for path in PATHS}:
        raise ValueError("Untrusted payment endpoint")
    if not isinstance(timeout, (int, float)) or not 0 < timeout <= 10:
        raise ValueError("Invalid timeout")
    connection = None
    failed = False
    result = None
    try:
        body = json.dumps(payload, allow_nan=False).encode("utf-8")
        connection = http.client.HTTPSConnection(
            host, timeout=timeout, context=ssl.create_default_context()
        )
        connection.request(
            "POST",
            url[len(origin) :],
            body=body,
            headers={"Content-Type": "application/json", "Accept": "application/json"},
        )
        response = connection.getresponse()
        if response.status != 200:
            raise OSError("Sandbox response unresolved")
        raw = response.read(MAX_RESPONSE + 1)
        if len(raw) > MAX_RESPONSE:
            raise OSError("Sandbox response unresolved")
        result = json.loads(
            raw.decode("utf-8"), object_pairs_hook=_unique_pairs, parse_constant=_invalid_constant
        )
        if not isinstance(result, dict):
            raise ValueError("Invalid response")
    except (OSError, ValueError, http.client.HTTPException, RecursionError):
        failed = True
    finally:
        if connection is not None:
            try:
                connection.close()
            except OSError:
                pass
    if failed:
        raise OSError(f"{label} response unresolved")
    return result
