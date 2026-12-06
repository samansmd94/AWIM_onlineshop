from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from apps.payments.zarinpal import ORIGIN, SandboxAdapter

AUTHORITY = "S" + "1" * 35


@pytest.fixture
def adapter():
    transport = Mock()
    return SandboxAdapter(
        "11111111-1111-1111-1111-111111111111", "http://localhost:8000/", transport
    )


def test_sandbox_contract(adapter):
    attempt = SimpleNamespace(amount=1234, currency="IRT", authority=AUTHORITY)
    adapter.transport.return_value = {"data": {"code": 100, "authority": AUTHORITY}}
    assert adapter.request(attempt) == AUTHORITY
    assert adapter.transport.call_args.args[0] == ORIGIN + "/pg/v4/payment/request.json"
    assert adapter.transport.call_args.args[1]["amount"] == 12340
    assert adapter.redirect_url(AUTHORITY) == ORIGIN + "/pg/StartPay/" + AUTHORITY
    adapter.transport.return_value = {"data": {"code": 100, "ref_id": 123}}
    assert adapter.verify(attempt).reference == "123"
    assert adapter.transport.call_args.args[0] == ORIGIN + "/pg/v4/payment/verify.json"
    assert adapter.transport.call_args.args[1]["amount"] == 12340
    adapter.inquiry(AUTHORITY)
    assert adapter.transport.call_args.args[0] == ORIGIN + "/pg/v4/payment/inquiry.json"


@pytest.mark.parametrize(
    "response",
    [None, {}, {"data": {"code": 101}}, {"data": {"code": 100, "ref_id": 1, "amount": 1}}],
)
def test_unresolved(adapter, response):
    adapter.transport.return_value = response
    assert (
        adapter.verify(SimpleNamespace(amount=1234, currency="IRT", authority=AUTHORITY)).state
        == "unknown"
    )


def test_unsafe_redirect(adapter):
    with pytest.raises(ValueError):
        adapter.redirect_url("https://example.com")


def test_timeout(adapter):
    adapter.transport.side_effect = TimeoutError
    assert (
        adapter.verify(SimpleNamespace(amount=1234, currency="IRT", authority=AUTHORITY)).state
        == "unknown"
    )
