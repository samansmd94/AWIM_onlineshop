"""Keep Django's synchronous transaction lifecycle outside Playwright's loop."""

from concurrent.futures import ThreadPoolExecutor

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
        yield context.new_page()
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
