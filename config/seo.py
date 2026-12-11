"""Explicit public-origin and crawl policy; no request-host trust."""

from urllib.parse import urlsplit

from django.core.exceptions import ImproperlyConfigured


def public_origin(value):
    if not value:
        return ""
    try:
        parsed = urlsplit(value)
        valid = (
            parsed.scheme == "https"
            and parsed.hostname
            and not parsed.username
            and not parsed.password
            and parsed.path in ("", "/")
            and not parsed.query
            and not parsed.fragment
            and not any(c.isspace() for c in value)
            and parsed.port in (None, 443)
        )
    except ValueError:
        valid = False
    if not valid:
        raise ImproperlyConfigured("PUBLIC_SITE_ORIGIN must be an HTTPS origin")
    return value.rstrip("/")
