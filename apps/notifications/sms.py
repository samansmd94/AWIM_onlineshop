"""OTP delivery boundary. Provider acceptance does not prove handset delivery."""

import http.client
import json
import re
import ssl
from enum import StrEnum
from urllib.parse import quote, urlencode

from django.conf import settings
from django.views.decorators.debug import sensitive_variables

from config.settings.sms import valid_kavenegar_config

HOST = "api.kavenegar.com"
MAX_RESPONSE = 65536
ACCEPTED_STATES = frozenset({1, 4, 5, 10})
REJECTED_STATES = frozenset({6, 11, 13, 14, 100})


class DeliveryFailure(StrEnum):
    CONFIGURATION = "configuration"
    REJECTED = "rejected"
    AMBIGUOUS = "ambiguous"
    INVALID_RESPONSE = "invalid_response"


class SmsUnavailable(Exception):
    def __init__(self, category=DeliveryFailure.AMBIGUOUS):
        self.category = category
        super().__init__("SMS delivery unavailable")


def ensure_available():
    mode = settings.SMS_MODE
    if mode == "console" and settings.DEBUG and settings.OTP_CONSOLE_SMS:
        return
    if (
        mode == "kavenegar"
        and not settings.OTP_CONSOLE_SMS
        and settings.KAVENEGAR_NETWORK_ENABLED
        and valid_kavenegar_config(
            settings.KAVENEGAR_API_KEY,
            settings.KAVENEGAR_OTP_TEMPLATE,
            settings.KAVENEGAR_TIMEOUT_SECONDS,
        )
    ):
        return
    raise SmsUnavailable(DeliveryFailure.CONFIGURATION)


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate response key")
        result[key] = value
    return result


def _invalid_constant(_):
    raise ValueError("Invalid response constant")


@sensitive_variables()
def _request(path):
    """Fixed-host GET; timeout applies to socket operations, not wall-clock total."""
    connection = None
    failure = None
    raw = None
    try:
        connection = http.client.HTTPSConnection(
            HOST,
            timeout=settings.KAVENEGAR_TIMEOUT_SECONDS,
            context=ssl.create_default_context(),
        )
        connection.request("GET", path, headers={"Accept": "application/json"})
        response = connection.getresponse()
        if response.status != 200:
            failure = (
                DeliveryFailure.REJECTED
                if 400 <= response.status < 500 and response.status not in {408, 409}
                else DeliveryFailure.AMBIGUOUS
            )
        else:
            raw = response.read(MAX_RESPONSE + 1)
    except (OSError, ValueError, http.client.HTTPException):
        failure = DeliveryFailure.AMBIGUOUS
    finally:
        if connection is not None:
            try:
                connection.close()
            except OSError:
                pass
    # Raise outside the exception handler so the authenticated URL and token
    # cannot survive as an exception cause or context.
    if failure:
        raise SmsUnavailable(failure)
    if raw is None or len(raw) > MAX_RESPONSE:
        raise SmsUnavailable(DeliveryFailure.INVALID_RESPONSE)
    try:
        data = json.loads(
            raw.decode("utf-8"), object_pairs_hook=_unique_pairs, parse_constant=_invalid_constant
        )
    except (ValueError, RecursionError):
        data = None
    if not isinstance(data, dict):
        raise SmsUnavailable(DeliveryFailure.INVALID_RESPONSE)
    return data


@sensitive_variables()
def _validate_acceptance(data, mobile):
    result = data.get("return")
    if not isinstance(result, dict) or type(result.get("status")) is not int:
        raise SmsUnavailable(DeliveryFailure.INVALID_RESPONSE)
    if result["status"] != 200:
        raise SmsUnavailable(
            DeliveryFailure.AMBIGUOUS
            if result["status"] in {408, 409} or result["status"] >= 500
            else DeliveryFailure.REJECTED
        )
    entries = data.get("entries")
    if not isinstance(entries, list) or len(entries) != 1 or not isinstance(entries[0], dict):
        raise SmsUnavailable(DeliveryFailure.INVALID_RESPONSE)
    entry = entries[0]
    state = entry.get("status")
    if (
        type(entry.get("messageid")) is not int
        or entry["messageid"] <= 0
        or entry.get("receptor") != mobile
        or type(state) is not int
    ):
        raise SmsUnavailable(DeliveryFailure.INVALID_RESPONSE)
    if state in REJECTED_STATES:
        raise SmsUnavailable(DeliveryFailure.REJECTED)
    if state not in ACCEPTED_STATES:
        raise SmsUnavailable(DeliveryFailure.INVALID_RESPONSE)


@sensitive_variables()
def send_otp(mobile, code):
    ensure_available()
    if (
        not isinstance(mobile, str)
        or not re.fullmatch(r"09[0-9]{9}", mobile)
        or not isinstance(code, str)
        or not re.fullmatch(r"[0-9]{5}", code)
    ):
        raise SmsUnavailable(DeliveryFailure.CONFIGURATION)
    if settings.SMS_MODE == "console":
        print(f"[development SMS] {mobile[:4]}***{mobile[-2:]} sign-in code: {code}", flush=True)
        return
    query = urlencode(
        {"receptor": mobile, "token": code, "template": settings.KAVENEGAR_OTP_TEMPLATE}
    )
    key = quote(settings.KAVENEGAR_API_KEY, safe="")
    path = f"/v1/{key}/verify/lookup.json?{query}"
    _validate_acceptance(_request(path), mobile)
