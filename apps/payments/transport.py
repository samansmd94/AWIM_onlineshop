"""Restricted sandbox JSON transport. Never retries or follows redirects."""

import http.client
import json
import ssl

from django.conf import settings

HOST = "sandbox.zarinpal.com"
ORIGIN = f"https://{HOST}"
PATHS = frozenset(f"/pg/v4/payment/{op}.json" for op in ("request", "verify", "inquiry"))
MAX_RESPONSE = 65536


def sandbox_transport(url, payload, *, timeout=10):
    if not (
        settings.PAYMENT_MODE == "sandbox"
        and settings.PAYMENT_ALLOW_MOCK
        and settings.ZARINPAL_NETWORK_ENABLED
    ):
        raise OSError("External transactions disabled")
    if url not in {ORIGIN + path for path in PATHS}:
        raise ValueError("Untrusted sandbox endpoint")
    if not isinstance(timeout, (int, float)) or not 0 < timeout <= 10:
        raise ValueError("Invalid timeout")
    connection = None
    try:
        body = json.dumps(payload, allow_nan=False).encode("utf-8")
        connection = http.client.HTTPSConnection(
            HOST, timeout=timeout, context=ssl.create_default_context()
        )
        connection.request(
            "POST",
            url[len(ORIGIN) :],
            body=body,
            headers={"Content-Type": "application/json", "Accept": "application/json"},
        )
        response = connection.getresponse()
        if response.status != 200:
            raise OSError("Sandbox response unresolved")
        raw = response.read(MAX_RESPONSE + 1)
        if len(raw) > MAX_RESPONSE:
            raise OSError("Sandbox response unresolved")
        result = json.loads(raw)
        if not isinstance(result, dict):
            raise ValueError("Invalid response")
        return result
    except (OSError, ValueError, http.client.HTTPException, RecursionError):
        raise OSError("Sandbox response unresolved") from None
    finally:
        if connection is not None:
            connection.close()
