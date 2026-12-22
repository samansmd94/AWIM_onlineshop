import logging

from django.http import HttpResponse
from django.test import RequestFactory

from config.operations import SafeFormatter, request_events, request_id


def test_request_correlation_excludes_untrusted_data(caplog):
    request = RequestFactory().get("/admin/?secret=sensitive", HTTP_X_REQUEST_ID="untrusted")
    handler = request_events(lambda req: HttpResponse(status=403))
    with caplog.at_level(logging.INFO, logger="awim.events"):
        first = handler(request)
        second = handler(request)
    assert first["X-Request-ID"] != second["X-Request-ID"]
    assert request_id.get() == "-"
    assert "area=admin status=403" in caplog.text
    assert "sensitive" not in caplog.text and "untrusted" not in caplog.text


def test_django_error_format_omits_raw_metadata():
    record = logging.LogRecord("django", logging.ERROR, "", 1, "secret%s", ("private",), None)
    assert SafeFormatter().format(record) == "ERROR request=- django_event"
