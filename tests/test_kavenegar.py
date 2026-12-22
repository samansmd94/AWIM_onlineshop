import json
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Event
from unittest.mock import Mock
from urllib.parse import parse_qs, urlsplit

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.db import DatabaseError, close_old_connections, connection
from django.test import RequestFactory
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import override
from django.views.debug import SafeExceptionReporterFilter

from apps.accounts import otp
from apps.accounts.models import OtpChallenge, User
from apps.notifications import sms
from config.settings.sms import sms_config

MOBILE = "09123456789"
KEY = "synthetic-key+/="
CODE = "00123"


def accepted(state=1):
    return {
        "return": {"status": 200},
        "entries": [{"messageid": 1234, "receptor": MOBILE, "status": state}],
    }


@pytest.fixture
def provider(settings, monkeypatch):
    settings.SMS_MODE = "kavenegar"
    settings.OTP_CONSOLE_SMS = False
    settings.KAVENEGAR_NETWORK_ENABLED = True
    settings.KAVENEGAR_API_KEY = KEY
    settings.KAVENEGAR_OTP_TEMPLATE = "verify-otp"
    settings.KAVENEGAR_TIMEOUT_SECONDS = 3
    response = Mock(status=200)
    response.read.return_value = json.dumps(accepted()).encode()
    transport = Mock()
    transport.getresponse.return_value = response
    factory = Mock(return_value=transport)
    monkeypatch.setattr(sms.http.client, "HTTPSConnection", factory)
    monkeypatch.setattr(otp.secrets, "randbelow", lambda _: 123)
    return factory, transport, response


@pytest.mark.parametrize("state", [1, 4, 5, 10])
def test_accepted_request(provider, state):
    factory, transport, response = provider
    response.read.return_value = json.dumps(accepted(state)).encode()
    sms.send_otp(MOBILE, CODE)
    factory.assert_called_once()
    assert factory.call_args.args == ("api.kavenegar.com",)
    assert factory.call_args.kwargs["timeout"] == 3
    tls = factory.call_args.kwargs["context"]
    assert tls.check_hostname and tls.verify_mode == sms.ssl.CERT_REQUIRED
    method, path = transport.request.call_args.args
    assert method == "GET"
    parts = urlsplit(path)
    assert parts.path == "/v1/synthetic-key%2B%2F%3D/verify/lookup.json"
    assert not parts.netloc
    assert parse_qs(parts.query) == {
        "receptor": [MOBILE],
        "token": [CODE],
        "template": ["verify-otp"],
    }
    response.read.assert_called_once_with(sms.MAX_RESPONSE + 1)
    transport.close.assert_called_once()


@pytest.mark.parametrize(
    "status,category",
    [
        (302, "ambiguous"),
        (401, "rejected"),
        (404, "rejected"),
        (408, "ambiguous"),
        (429, "rejected"),
        (409, "ambiguous"),
        (503, "ambiguous"),
    ],
)
def test_http_errors_no_redirect_or_retry(provider, status, category):
    factory, transport, response = provider
    response.status = status
    with pytest.raises(sms.SmsUnavailable) as error:
        sms.send_otp(MOBILE, CODE)
    assert error.value.category == category
    factory.assert_called_once()
    transport.request.assert_called_once()
    response.read.assert_not_called()
    transport.close.assert_called_once()


@pytest.mark.parametrize("state", [6, 11, 13, 14, 100])
def test_provider_rejection(provider, state):
    provider[2].read.return_value = json.dumps(accepted(state)).encode()
    with pytest.raises(sms.SmsUnavailable, match="SMS delivery unavailable") as error:
        sms.send_otp(MOBILE, CODE)
    assert error.value.category == "rejected"


@pytest.mark.parametrize(
    "status,category",
    [
        (401, "rejected"),
        (404, "rejected"),
        (409, "ambiguous"),
        (424, "rejected"),
        (432, "rejected"),
        (503, "ambiguous"),
    ],
)
def test_provider_status(provider, status, category):
    provider[2].read.return_value = json.dumps(
        {"return": {"status": status}, "entries": []}
    ).encode()
    with pytest.raises(sms.SmsUnavailable) as error:
        sms.send_otp(MOBILE, CODE)
    assert error.value.category == category


@pytest.mark.parametrize(
    "body",
    [
        b"not json",
        b"\xff",
        b"{}",
        b"[]",
        b'{"return":{"status":200,"status":200}}',
        b'{"return":NaN}',
        b"x" * (sms.MAX_RESPONSE + 1),
        json.dumps(accepted(2)).encode(),
        json.dumps({"return": {"status": 200}, "entries": []}).encode(),
        json.dumps(
            {
                "return": {"status": 200},
                "entries": [{"messageid": True, "receptor": MOBILE, "status": 1}],
            }
        ).encode(),
        json.dumps(
            {
                "return": {"status": 200},
                "entries": [{"messageid": 1, "receptor": "09999999999", "status": 1}],
            }
        ).encode(),
    ],
)
def test_invalid_response(provider, body):
    provider[2].read.return_value = body
    with pytest.raises(sms.SmsUnavailable) as error:
        sms.send_otp(MOBILE, CODE)
    assert error.value.category == "invalid_response"


@pytest.mark.parametrize(
    "exception", [TimeoutError, ConnectionResetError, sms.http.client.HTTPException]
)
def test_transport_error_is_redacted(provider, exception, caplog, capsys, settings):
    settings.DEBUG = False
    provider[1].request.side_effect = exception(f"https://api.kavenegar.com/v1/{KEY}?token={CODE}")
    with pytest.raises(sms.SmsUnavailable) as error:
        sms.send_otp(MOBILE, CODE)
    assert error.value.category == "ambiguous"
    assert error.value.__cause__ is None and error.value.__context__ is None
    reporter = SafeExceptionReporterFilter()
    tb = error.value.__traceback__
    while tb:
        if tb.tb_frame.f_code.co_name in {"send_otp", "_request"}:
            variables = dict(reporter.get_traceback_frame_variables(None, tb.tb_frame))
            assert all(value == reporter.cleansed_substitute for value in variables.values())
        tb = tb.tb_next
    assert KEY not in str(error.value) + caplog.text + capsys.readouterr().out
    assert CODE not in str(error.value) + caplog.text
    provider[1].request.assert_called_once()


@pytest.mark.parametrize(
    "setting,value",
    [
        ("KAVENEGAR_NETWORK_ENABLED", False),
        ("KAVENEGAR_API_KEY", ""),
        ("KAVENEGAR_OTP_TEMPLATE", ""),
        ("OTP_CONSOLE_SMS", True),
        ("SMS_MODE", "disabled"),
    ],
)
def test_configuration_preflight(provider, settings, setting, value):
    setattr(settings, setting, value)
    with pytest.raises(sms.SmsUnavailable) as error:
        sms.send_otp(MOBILE, CODE)
    assert error.value.category == "configuration"
    provider[0].assert_not_called()


@pytest.fixture
def clean_env(monkeypatch):
    for key in (
        "SMS_MODE",
        "OTP_CONSOLE_SMS",
        "KAVENEGAR_NETWORK_ENABLED",
        "KAVENEGAR_API_KEY",
        "KAVENEGAR_OTP_TEMPLATE",
        "KAVENEGAR_TIMEOUT_SECONDS",
    ):
        monkeypatch.delenv(key, raising=False)
    return monkeypatch


def test_default_sms_configuration(clean_env):
    assert sms_config()["SMS_MODE"] == "disabled"
    assert not sms_config()["KAVENEGAR_NETWORK_ENABLED"]
    assert sms_config(development=True)["OTP_CONSOLE_SMS"]


@pytest.mark.parametrize(
    "env",
    [
        {"SMS_MODE": "console"},
        {"SMS_MODE": "kavenegar"},
        {"KAVENEGAR_NETWORK_ENABLED": "1"},
        {"OTP_CONSOLE_SMS": "1"},
        {"KAVENEGAR_TIMEOUT_SECONDS": "11"},
        {"SMS_MODE": "invalid"},
    ],
)
def test_unsafe_production_configuration(clean_env, env):
    for name, value in env.items():
        clean_env.setenv(name, value)
    with pytest.raises(ImproperlyConfigured):
        sms_config()


def test_explicit_configured_mode(clean_env):
    for key, value in {
        "SMS_MODE": "kavenegar",
        "KAVENEGAR_API_KEY": KEY,
        "KAVENEGAR_OTP_TEMPLATE": "verify-otp",
    }.items():
        clean_env.setenv(key, value)
    assert not sms_config()["KAVENEGAR_NETWORK_ENABLED"]
    clean_env.setenv("KAVENEGAR_NETWORK_ENABLED", "1")
    assert sms_config()["KAVENEGAR_NETWORK_ENABLED"]


@pytest.mark.parametrize(
    "remote,forwarded,trusted,expected",
    [
        ("", "203.0.113.8", True, "203.0.113.8"),
        ("", "2001:db8::1", True, "2001:db8::1"),
        ("", "::ffff:203.0.113.8", True, "203.0.113.8"),
        ("", "203.0.113.8, 203.0.113.9", True, "unknown"),
        ("", "203.0.113.8", False, "unknown"),
        ("192.0.2.1", "203.0.113.8", True, "192.0.2.1"),
        ("192.0.2.1", "203.0.113.9", False, "192.0.2.1"),
    ],
)
def test_proxy_network_identity(settings, remote, forwarded, trusted, expected):
    settings.OTP_TRUST_UNIX_PROXY = trusted
    request = RequestFactory().get("/", REMOTE_ADDR=remote, HTTP_X_FORWARDED_FOR=forwarded)
    assert otp.request_network_key(request) == otp.network_key(expected)


@pytest.mark.django_db
def test_mocked_login(client, provider):
    response = client.post(reverse("accounts:sign_in"), {"mobile": MOBILE, "next": "//example.org"})
    assert response.url == reverse("accounts:verify")
    challenge = OtpChallenge.objects.get()
    assert challenge.digest != CODE
    assert client.post(reverse("accounts:verify"), {"code": CODE}).url == reverse("home")
    assert User.objects.count() == 1
    assert otp.verify(challenge.pk, MOBILE, CODE) is None
    provider[1].request.assert_called_once()


@pytest.mark.django_db
@pytest.mark.parametrize("failure", ["reject", "timeout", "network", "malformed"])
def test_failed_delivery_counts_and_cooldown(provider, failure):
    transport, response = provider[1:]
    if failure == "reject":
        response.status = 401
    elif failure == "timeout":
        transport.request.side_effect = TimeoutError
    elif failure == "network":
        transport.request.side_effect = ConnectionResetError
    else:
        response.read.return_value = b"not json"
    with pytest.raises(sms.SmsUnavailable):
        otp.issue(MOBILE, "network")
    challenge = OtpChallenge.objects.get()
    assert challenge.closed and otp.verify(challenge.pk, MOBILE, CODE) is None
    with pytest.raises(otp.SendLimited):
        otp.issue(MOBILE, "network")
    transport.request.assert_called_once()
    OtpChallenge.objects.update(created_at=timezone.now() - timedelta(seconds=61))
    transport.request.side_effect = None
    response.status = 200
    response.read.return_value = json.dumps(accepted()).encode()
    assert otp.issue(MOBILE, "network").pk != challenge.pk
    assert transport.request.call_count == 2


@pytest.mark.django_db
@pytest.mark.parametrize("language", ["fa", "en"])
def test_localized_failure(client, provider, language):
    from django.utils.translation import gettext

    provider[2].status = 401
    client.cookies["django_language"] = language
    response = client.post(reverse("accounts:sign_in"), {"mobile": MOBILE})
    with override(language):
        expected = gettext("Sending a code is temporarily unavailable.")
    assert expected in response.content.decode()
    assert "customer_otp" not in client.session
    assert KEY not in response.content.decode()


@pytest.mark.django_db(transaction=True)
def test_delayed_response_cannot_reactivate_superseded_challenge(provider):
    assert connection.vendor == "postgresql"
    entered, release = Event(), Event()
    original_request = provider[1].request

    def delay(*args, **kwargs):
        assert not connection.in_atomic_block
        if not entered.is_set():
            entered.set()
            assert release.wait(10)

    original_request.side_effect = delay

    def first():
        close_old_connections()
        try:
            with pytest.raises(sms.SmsUnavailable):
                otp.issue(MOBILE, "network")
        finally:
            connection.close()

    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(first)
        try:
            assert entered.wait(10)
            with pytest.raises(otp.SendLimited):
                otp.issue(MOBILE, "network")
            old = OtpChallenge.objects.get()
            OtpChallenge.objects.update(created_at=timezone.now() - timedelta(seconds=61))
            new = otp.issue(MOBILE, "network", old.pk)
            assert not new.closed
        finally:
            release.set()
        future.result(timeout=10)
    old.refresh_from_db()
    assert old.closed and otp.verify(old.pk, MOBILE, CODE) is None
    assert original_request.call_count == 2


@pytest.mark.django_db
def test_expiration_during_delivery(provider):
    provider[1].request.side_effect = lambda *a, **k: OtpChallenge.objects.update(
        expires_at=timezone.now()
    )
    with pytest.raises(sms.SmsUnavailable):
        otp.issue(MOBILE, "network")
    assert OtpChallenge.objects.get().closed


@pytest.mark.django_db
def test_acceptance_local_persistence_failure(provider, monkeypatch, client):
    def fail(*args, **kwargs):
        raise DatabaseError("synthetic failure")

    monkeypatch.setattr(OtpChallenge, "refresh_from_db", fail)
    response = client.post(reverse("accounts:sign_in"), {"mobile": MOBILE})
    assert response.status_code == 200 and "customer_otp" not in client.session
    assert OtpChallenge.objects.count() == 1
    assert not User.objects.exists()
    with pytest.raises(otp.SendLimited):
        otp.issue(MOBILE, "network")
    provider[1].request.assert_called_once()
