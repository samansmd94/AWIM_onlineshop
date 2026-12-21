"""Version 4 gateway contract; provider evidence is bound to the attempt."""

import hashlib
import re
import uuid

from django.views.decorators.debug import sensitive_variables

from .gateway import RequestRejected, Result

ORIGIN = "https://sandbox.zarinpal.com"
PRODUCTION_ORIGIN = "https://payment.zarinpal.com"


def disabled_transport(*args, **kwargs):
    raise OSError("External transactions disabled")


class SandboxAdapter:
    origin = ORIGIN
    prefix = "S"
    environment = "sandbox"

    @sensitive_variables()
    def __init__(self, merchant_id, callback_url, transport):
        if str(uuid.UUID(merchant_id)) != merchant_id:
            raise ValueError("Invalid merchant identifier")
        self.merchant_id = merchant_id
        self.merchant_fingerprint = hashlib.sha256(merchant_id.encode()).hexdigest()
        self.callback_url = callback_url
        self.transport = transport

    def amount(self, attempt):
        minimum = 1000 if self.environment == "sandbox" else 1
        if (
            attempt.currency != "IRT"
            or type(attempt.amount) is not int
            or not minimum <= attempt.amount <= 100_000_000
        ):
            raise ValueError("Invalid payment amount")
        return attempt.amount * 10

    @sensitive_variables()
    def call(self, operation, **payload):
        try:
            response = self.transport(
                f"{self.origin}/pg/v4/payment/{operation}.json",
                {"merchant_id": self.merchant_id, **payload},
                timeout=10,
            )
            data = response.get("data")
            errors = response.get("errors", [])
            # Documented validation/terminal rejections establish no authority.
            if (
                operation == "request"
                and data in (None, [], {})
                and isinstance(errors, dict)
                and type(errors.get("code")) is int
                and errors["code"] in {-9, -10, -11, -13, -14, -15, -16, -17, -18, -19, -40, -41}
            ):
                raise RequestRejected("Gateway rejected request")
            if errors != [] or not isinstance(data, dict):
                return {}
            return data
        except (OSError, ValueError, AttributeError):
            return {}

    @sensitive_variables()
    def request(self, attempt):
        data = self.call(
            "request",
            amount=self.amount(attempt),
            currency="IRR",
            callback_url=self.callback_url,
            description="AWIM order",
        )
        authority = data.get("authority")
        if (
            type(data.get("code")) is not int
            or data["code"] != 100
            or not self.valid_authority(authority)
        ):
            raise TimeoutError("Unresolved gateway request")
        return authority

    def valid_authority(self, authority):
        return (
            isinstance(authority, str)
            and re.fullmatch(self.prefix + r"[a-zA-Z0-9]{35}", authority) is not None
        )

    def redirect_url(self, authority):
        if not self.valid_authority(authority):
            raise ValueError("Invalid authority")
        return f"{self.origin}/pg/StartPay/{authority}"

    @sensitive_variables()
    def verify(self, attempt):
        if not self.valid_authority(attempt.authority):
            return Result("unknown", code="invalid_authority")
        amount = self.amount(attempt)
        data = self.call("verify", amount=amount, authority=attempt.authority)
        reference, code = data.get("ref_id"), data.get("code")
        if (
            type(code) is int
            and code in (100, 101)
            and type(reference) is int
            and 0 < reference < 10**100
            and type(data.get("amount", amount)) is int
            and data.get("amount", amount) == amount
            and data.get("authority", attempt.authority) == attempt.authority
            and data.get("merchant_id", self.merchant_id) == self.merchant_id
        ):
            # Code 101 only recovers with a positive reference and explicit matching
            # amount and authority; the provider's 101 payload does not guarantee these.
            if code == 100 or (
                data.get("amount") == amount and data.get("authority") == attempt.authority
            ):
                return Result("verified", str(reference), str(code))
        return Result(
            "unknown", code="already_verified_unresolved" if code == 101 else "unresolved_response"
        )

    def inquiry(self, authority):
        if not self.valid_authority(authority):
            raise ValueError("Invalid authority")
        return self.call("inquiry", authority=authority)


class ProductionAdapter(SandboxAdapter):
    origin = PRODUCTION_ORIGIN
    prefix = "A"
    environment = "production"
