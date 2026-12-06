from unittest.mock import Mock

import pytest

from apps.payments import transport


@pytest.fixture
def network(settings, monkeypatch):
    settings.PAYMENT_MODE = "sandbox"
    settings.PAYMENT_ALLOW_MOCK = True
    settings.ZARINPAL_NETWORK_ENABLED = True
    connection = Mock()
    factory = Mock(return_value=connection)
    monkeypatch.setattr(transport.http.client, "HTTPSConnection", factory)
    response = connection.getresponse.return_value
    response.status = 200
    response.read.return_value = b'{"data":{"code":100}}'
    return factory, connection, response


@pytest.mark.parametrize("operation", ["request", "verify", "inquiry"])
def test_allowed_endpoint(network, operation):
    factory, connection, response = network
    path = f"/pg/v4/payment/{operation}.json"
    assert transport.sandbox_transport(transport.ORIGIN + path, {}) == {"data": {"code": 100}}
    assert factory.call_args.args == (transport.HOST,)
    assert factory.call_args.kwargs["context"].check_hostname
    assert factory.call_args.kwargs["timeout"] == 10
    assert connection.request.call_args.args[:2] == ("POST", path)
    response.read.assert_called_once_with(transport.MAX_RESPONSE + 1)
    connection.close.assert_called_once()


@pytest.mark.parametrize(
    "url",
    [
        "http://sandbox.zarinpal.com/pg/v4/payment/request.json",
        "https://payment.zarinpal.com/pg/v4/payment/request.json",
        "https://sandbox.zarinpal.com.evil.test/pg/v4/payment/request.json",
        "https://sandbox.zarinpal.com/other",
    ],
)
def test_reject_url(network, url):
    with pytest.raises(ValueError):
        transport.sandbox_transport(url, {})
    network[0].assert_not_called()


@pytest.mark.parametrize("status", [302, 400, 500])
def test_http_error(network, status):
    network[2].status = status
    with pytest.raises(OSError, match="unresolved"):
        transport.sandbox_transport(transport.ORIGIN + "/pg/v4/payment/request.json", {})
    network[1].request.assert_called_once()
    network[2].read.assert_not_called()


@pytest.mark.parametrize("raw", [b"not json", b"[]", b"x" * (transport.MAX_RESPONSE + 1)])
def test_bad_response(network, raw):
    network[2].read.return_value = raw
    with pytest.raises(OSError, match="unresolved"):
        transport.sandbox_transport(transport.ORIGIN + "/pg/v4/payment/verify.json", {})


def test_timeout(network):
    network[1].getresponse.side_effect = TimeoutError("secret")
    with pytest.raises(OSError, match="^Sandbox response unresolved$"):
        transport.sandbox_transport(transport.ORIGIN + "/pg/v4/payment/request.json", {})
    network[1].request.assert_called_once()


@pytest.mark.parametrize(
    "mode,enabled,allowed",
    [
        ("disabled", True, True),
        ("mock", True, True),
        ("sandbox", False, True),
        ("sandbox", True, False),
        ("production", True, True),
    ],
)
def test_activation_guard(network, settings, mode, enabled, allowed):
    settings.PAYMENT_MODE = mode
    settings.ZARINPAL_NETWORK_ENABLED = enabled
    settings.PAYMENT_ALLOW_MOCK = allowed
    with pytest.raises(OSError, match="disabled"):
        transport.sandbox_transport(transport.ORIGIN + "/pg/v4/payment/request.json", {})
    network[0].assert_not_called()


def test_transport_adapter_contract(network):
    from types import SimpleNamespace

    from apps.payments.zarinpal import SandboxAdapter

    adapter = SandboxAdapter(
        "11111111-1111-1111-1111-111111111111",
        "http://localhost:8000/payments/callback/",
        transport.sandbox_transport,
    )
    authority = "S" + "1" * 35
    attempt = SimpleNamespace(amount=1200, currency="IRT", authority=authority)
    network[2].read.side_effect = [
        b'{"data":{"code":100,"authority":"' + authority.encode() + b'"}}',
        b'{"data":{"code":100,"ref_id":123}}',
    ]
    assert adapter.request(attempt) == authority
    assert adapter.verify(attempt).reference == "123"
    import json

    payload = json.loads(network[1].request.call_args.kwargs["body"])
    assert payload["amount"] == 12000
    assert payload["authority"] == authority
