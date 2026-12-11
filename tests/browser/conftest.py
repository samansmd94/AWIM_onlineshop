"""Keep Django's synchronous transaction lifecycle outside Playwright's loop."""

from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit

import pytest
from django.db import connections
from playwright.sync_api import sync_playwright


@pytest.fixture
def browser(site, browser_name, browser_type_launch_args):
    # site depends on transactional_db. Close Playwright before Django flushes.
    with sync_playwright() as playwright:
        instance = getattr(playwright, browser_name).launch(**browser_type_launch_args)
        try:
            yield instance
        finally:
            instance.close()


@pytest.fixture
def page(browser):
    context = browser.new_context()
    try:
        page = context.new_page()

        # Avoid logging request bodies, query strings, cookies or console text.
        def static_response(response):
            path = urlsplit(response.url).path
            if path.startswith("/static/"):
                print(f"static response: {response.status} {path}")

        def failed_request(request):
            path = urlsplit(request.url).path
            if path.startswith("/static/"):
                print(f"static request failed: {path}")

        page.on("response", static_response)
        page.on("requestfailed", failed_request)
        page.on("pageerror", lambda _: print("Browser JavaScript exception (details redacted)"))
        page.on(
            "console",
            lambda msg: (
                print("Browser console error (details redacted)") if msg.type == "error" else None
            ),
        )
        yield page
    finally:
        context.close()


@pytest.fixture
def orm(transactional_db):
    """Run committed ORM work on a separate synchronous thread; return plain values."""

    def execute(fn, *args, **kwargs):
        try:
            return fn(*args, **kwargs)
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=1) as worker:
        yield lambda fn, *args, **kwargs: worker.submit(execute, fn, *args, **kwargs).result()
