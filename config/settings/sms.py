"""SMS settings validation without disclosing configuration values."""

import os
import re

from django.core.exceptions import ImproperlyConfigured
from django.views.decorators.debug import sensitive_variables


@sensitive_variables()
def valid_kavenegar_config(key, template, timeout):
    return (
        isinstance(key, str)
        and bool(re.fullmatch(r"[A-Za-z0-9_+/=-]{1,256}", key))
        and isinstance(template, str)
        and bool(re.fullmatch(r"[A-Za-z0-9_-]{1,100}", template))
        and type(timeout) is int
        and 1 <= timeout <= 10
    )


@sensitive_variables()
def sms_config(*, development=False):
    mode = os.environ.get("SMS_MODE", "console" if development else "disabled")
    network = os.environ.get("KAVENEGAR_NETWORK_ENABLED", "0")
    legacy = os.environ.get("OTP_CONSOLE_SMS")
    key = os.environ.get("KAVENEGAR_API_KEY", "")
    template = os.environ.get("KAVENEGAR_OTP_TEMPLATE", "")
    try:
        timeout = int(os.environ.get("KAVENEGAR_TIMEOUT_SECONDS", "5"))
    except ValueError:
        raise ImproperlyConfigured("Invalid SMS timeout configuration") from None
    if mode not in {"disabled", "console", "kavenegar"} or network not in {"0", "1"}:
        raise ImproperlyConfigured("Invalid SMS mode or networking configuration")
    if mode == "console" and not development:
        raise ImproperlyConfigured("Console SMS requires development settings")
    if legacy is not None and legacy != ("1" if mode == "console" else "0"):
        raise ImproperlyConfigured("Conflicting SMS mode and console configuration")
    if network == "1" and mode != "kavenegar":
        raise ImproperlyConfigured("SMS networking requires Kavenegar mode")
    if not 1 <= timeout <= 10:
        raise ImproperlyConfigured("Invalid SMS timeout configuration")
    if mode == "kavenegar" and not valid_kavenegar_config(key, template, timeout):
        raise ImproperlyConfigured("Incomplete or invalid Kavenegar configuration")
    return {
        "SMS_MODE": mode,
        "OTP_CONSOLE_SMS": mode == "console",
        "KAVENEGAR_API_KEY": key,
        "KAVENEGAR_OTP_TEMPLATE": template,
        "KAVENEGAR_NETWORK_ENABLED": network == "1",
        "KAVENEGAR_TIMEOUT_SECONDS": timeout,
    }
