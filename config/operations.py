"""Allowlisted production event metadata. Never interpolate request or provider data."""

import logging
from contextvars import ContextVar
from uuid import uuid4

from django.db import transaction

request_id = ContextVar("request_id", default="-")
logger = logging.getLogger("awim.events")


class SafeFormatter(logging.Formatter):
    def format(self, record):
        return f"{record.levelname} request={request_id.get()} django_event"


def payment_event(state):
    if state in {"ready", "verified", "failed", "cancelled", "unknown", "reconcile"}:
        transaction.on_commit(lambda: logger.info("payment state=%s", state), robust=True)


def request_events(get_response):
    def middleware(request):
        token = request_id.set(uuid4().hex)
        try:
            response = get_response(request)
            response["X-Request-ID"] = request_id.get()
            area = "admin" if request.path.startswith("/admin/") else "site"
            logger.info("request area=%s status=%d", area, response.status_code)
            return response
        finally:
            request_id.reset(token)

    return middleware


class EventFormatter(logging.Formatter):
    def format(self, record):
        return f"{record.levelname} request={request_id.get()} {record.getMessage()}"
