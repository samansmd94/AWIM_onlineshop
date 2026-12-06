"""Sandbox contract adapter with injectable transport."""

import re
import uuid

from .gateway import Result

ORIGIN = "https://sandbox.zarinpal.com"
AUTHORITY = re.compile(r"[AS][a-zA-Z0-9]{35}")


def disabled_transport(*args, **kwargs):
    raise OSError("External transactions disabled")


class SandboxAdapter:
    """Use an injected transport; the operational transport enforces sandbox-only access."""

    def __init__(self, merchant_id, callback_url, transport):
        if str(uuid.UUID(merchant_id)) != merchant_id:
            raise ValueError("Invalid merchant identifier")
        self.merchant_id = merchant_id
        self.callback_url = callback_url
        self.transport = transport

    @staticmethod
    def amount(attempt):
        if attempt.currency != "IRT" or type(attempt.amount) is not int or attempt.amount < 1000:
            raise ValueError("Invalid sandbox amount")
        return attempt.amount * 10

    def call(self, operation, **payload):
        try:
            response = self.transport(
                f"{ORIGIN}/pg/v4/payment/{operation}.json",
                {"merchant_id": self.merchant_id, **payload},
                timeout=10,
            )
            data = response.get("data")
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError, AttributeError):
            return {}

    def request(self, attempt):
        data = self.call(
            "request",
            amount=self.amount(attempt),
            callback_url=self.callback_url,
            description="Green Jewelry sandbox",
        )
        authority = data.get("authority")
        if data.get("code") != 100 or not self.valid_authority(authority):
            raise TimeoutError("Unresolved sandbox request")
        return authority

    @staticmethod
    def valid_authority(authority):
        return isinstance(authority, str) and AUTHORITY.fullmatch(authority) is not None

    def redirect_url(self, authority):
        if not self.valid_authority(authority):
            raise ValueError("Invalid authority")
        return f"{ORIGIN}/pg/StartPay/{authority}"

    def verify(self, attempt):
        if not self.valid_authority(attempt.authority):
            return Result("unknown", code="invalid_authority")
        amount = self.amount(attempt)
        data = self.call("verify", amount=amount, authority=attempt.authority)
        reference = data.get("ref_id")
        if (
            data.get("code") == 100
            and type(reference) is int
            and reference > 0
            and data.get("amount", amount) == amount
            and data.get("authority", attempt.authority) == attempt.authority
        ):
            return Result("verified", str(reference), "100")
        return Result("unknown", code="unresolved_response")

    def inquiry(self, authority):
        if not self.valid_authority(authority):
            raise ValueError("Invalid authority")
        return self.call("inquiry", authority=authority)
