from dataclasses import dataclass
from typing import Protocol

from django.conf import settings
from django.utils.translation import gettext as _

from .models import MockReceipt


@dataclass(frozen=True)
class Result:
    state: str
    reference: str | None = None
    code: str = ""


class RequestRejected(Exception):
    """Authoritative gateway request rejection without an authority."""


class Gateway(Protocol):
    def request(self, attempt) -> str: ...
    def verify(self, attempt) -> Result: ...


class MockGateway:
    def request(self, attempt):
        if settings.MOCK_PAYMENT_REQUEST_TIMEOUT:
            raise TimeoutError
        return str(attempt.identifier)

    def verify(self, attempt):
        if settings.MOCK_PAYMENT_VERIFY_TIMEOUT:
            raise TimeoutError
        outcome = (
            MockReceipt.objects.filter(attempt=attempt).values_list("outcome", flat=True).first()
        )
        if outcome == "success":
            return Result("verified", f"MOCK-{attempt.identifier}", "mock_verified")
        if outcome in ("failed", "cancelled"):
            return Result(outcome, code=f"mock_{outcome}")
        return Result("unknown", code="mock_pending")


def configured_provider():
    if (
        settings.PAYMENT_MODE == "production"
        and not settings.PAYMENT_ALLOW_MOCK
        and settings.ZARINPAL_NETWORK_ENABLED
    ):
        return "zarinpal", "production"
    if settings.PAYMENT_MODE == "sandbox" and settings.PAYMENT_ALLOW_MOCK:
        return "zarinpal", "sandbox"
    if settings.PAYMENT_MODE == "mock" and settings.PAYMENT_ALLOW_MOCK:
        return "mock", "test"
    return None


def gateway():
    if configured_provider() == ("zarinpal", "production"):
        from .zarinpal import ProductionAdapter

        return ProductionAdapter(
            settings.ZARINPAL_MERCHANT_ID,
            settings.ZARINPAL_CALLBACK_URL,
            settings.ZARINPAL_TRANSPORT,
        )

    if settings.PAYMENT_MODE == "sandbox" and settings.PAYMENT_ALLOW_MOCK:
        from .zarinpal import SandboxAdapter

        return SandboxAdapter(
            settings.ZARINPAL_MERCHANT_ID,
            settings.ZARINPAL_CALLBACK_URL,
            settings.ZARINPAL_TRANSPORT,
        )

    if settings.PAYMENT_MODE != "mock" or not settings.PAYMENT_ALLOW_MOCK:
        raise ValueError(_("The payment gateway is disabled."))
    return MockGateway()
