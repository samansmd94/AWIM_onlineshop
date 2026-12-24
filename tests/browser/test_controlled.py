"""Isolated PostgreSQL browser regressions; run explicitly with Playwright installed."""

import os
from pathlib import Path

import pytest
from django.urls import reverse
from PIL import Image

pytest.importorskip("playwright.sync_api")
from playwright.sync_api import expect  # noqa: E402

from apps.accounts import otp  # noqa: E402
from apps.accounts.models import OtpChallenge  # noqa: E402
from apps.notifications import sms  # noqa: E402

pytestmark = pytest.mark.django_db(transaction=True)


@pytest.fixture
def site(transactional_db, live_server, settings, monkeypatch, tmp_path):
    settings.DEBUG = True
    settings.MEDIA_ROOT = tmp_path
    image = tmp_path / "catalog" / "test.webp"
    image.parent.mkdir()
    Image.new("RGB", (32, 32), "white").save(image, "WEBP")
    settings.OTP_CONSOLE_SMS = True
    monkeypatch.setattr(sms, "send_otp", lambda mobile, code: None)
    monkeypatch.setattr(otp.secrets, "randbelow", lambda limit: 1234)
    return live_server.url


def capture_phase6(page, name):
    directory = os.environ.get("AWIM_PHASE6_SCREENSHOTS")
    if directory:
        page.screenshot(path=str(Path(directory) / (name + ".png")), animations="disabled")


def start(page, site, *, javascript=True):
    login = site + reverse("accounts:sign_in")
    verify = site + reverse("accounts:verify")
    page.goto(login)
    form = page.locator("form.account-form[method=post]").filter(
        has=page.locator("input[name=mobile]")
    )
    expect(form).to_have_count(1)
    expect(form).to_be_visible()
    form.locator("input[name=mobile]").fill("09123456789")
    with page.expect_response(lambda r: r.url == login and r.request.method == "POST") as response:
        form.locator("button[type=submit]").click()
    assert response.value.status == 302
    assert response.value.headers["location"] == reverse("accounts:verify")
    expect(page).to_have_url(verify)
    expect(page.locator("#id_code")).to_be_visible()
    if javascript:
        expect(page.locator("[data-otp-auto]")).to_have_attribute("data-otp-ready", "true")


def test_otp_counts(page, site):
    start(page, site)
    calls = []
    page.on(
        "request",
        lambda r: (
            calls.append(r) if r.method == "POST" and r.url.endswith("/account/verify/") else None
        ),
    )
    code = page.locator("#id_code")
    code.fill("9999")
    assert not calls
    with page.expect_response(lambda r: r.url.endswith("/account/verify/")):
        code.fill("99999")
    expect(page.locator("[data-otp-status]")).to_contain_text("معتبر نیست")
    assert len(calls) == 1
    code.dispatch_event("change")
    code.press("Enter")
    assert len(calls) == 1
    code.fill("۰۱۲۳۴")
    expect(page.locator(".desktop-logout")).to_be_attached()
    assert len(calls) == 2


def test_otp_static_asset_and_late_initialization(page, site):
    from django.contrib.staticfiles import finders

    asset = page.request.get(site + "/static/accounts/otp-auto.js?v=2")
    assert asset.status == 200
    assert asset.headers["content-type"].split(";")[0] in {
        "text/javascript",
        "application/javascript",
    }
    from pathlib import Path

    assert asset.body() == Path(finders.find("accounts/otp-auto.js")).read_bytes()
    start(page, site)
    # Delay only the enhancement script, not the OTP verification request.
    pending = []
    page.route("**/static/accounts/otp-auto.js?*", lambda route: pending.append(route))
    with page.expect_request("**/static/accounts/otp-auto.js?*"):
        page.reload(wait_until="commit")
    code = page.locator("#id_code")
    expect(code).to_be_visible()
    expect(page.locator("[data-otp-auto]")).not_to_have_attribute("data-otp-ready", "true")
    code.fill("01234")
    assert len(pending) == 1
    with page.expect_response(
        lambda r: r.url.endswith("/account/verify/") and r.request.method == "POST"
    ) as response:
        pending[0].fulfill(response=asset)
    assert response.value.status == 200
    expect(page.locator(".desktop-logout")).to_be_attached()


def test_otp_transport_before_server(page, site, orm):
    start(page, site)
    attempts = orm(lambda: OtpChallenge.objects.get().attempts)
    page.route(
        "**/account/verify/",
        lambda route: route.abort() if route.request.method == "POST" else route.continue_(),
    )
    page.locator("#id_code").fill("01234")
    expect(page.locator("[data-otp-retry]")).to_be_visible()
    assert orm(lambda: OtpChallenge.objects.get().attempts) == attempts
    page.unroute("**/account/verify/")
    page.locator("[data-otp-retry]").click()
    page.locator("#id_code").fill("01234")
    expect(page.locator(".desktop-logout")).to_be_attached()


def test_manual_otp_without_js(browser, site):
    context = browser.new_context(java_script_enabled=False, reduced_motion="reduce")
    try:
        page = context.new_page()
        start(page, site, javascript=False)
        page.locator("#id_code").fill("01234")
        page.locator("[data-otp-fallback]").click()
        expect(page.locator(".desktop-logout")).to_be_attached()
        page.goto(site + "/account/sign-out/confirm/")
        page.locator("#main form[action$='/sign-out/'] button[type=submit]").click()
        expect(page.locator(".desktop-logout")).to_have_count(0)
    finally:
        context.close()


@pytest.mark.parametrize("correct", [False, True])
def test_lost_response_after_processing(page, site, correct, orm):
    start(page, site)
    from apps.accounts.models import User
    from apps.cart.models import CartItem, MergeReceipt
    from apps.catalog.models import Category
    from tests.test_storefront import make_product

    # Seed a real guest cart before authentication, using the normal form.
    def seed():
        category = Category.objects.create(name="حلقه", slug="rings")
        return make_product(category, "merge-ring", stock=5)[0].slug

    # The existing challenge is retained while browsing and adding merchandise.
    page.goto(site + f"/product/{orm(seed)}/")
    page.locator("[data-detail-purchase] button").click()
    expect(page.locator("#desktop-cart-count")).to_have_text("۱")
    page.goto(site + reverse("accounts:verify"))
    expect(page.locator("#id_code")).to_be_visible()
    calls = []
    old_cookies = page.context.cookies()

    def lose_response(route):
        # Independent API context: server Set-Cookie cannot reach browser jar.
        # Use an independent standard HTTP request with original CSRF/session headers.
        from urllib.request import Request, urlopen

        request = route.request
        headers = request.all_headers()
        headers = {
            k: v
            for k, v in headers.items()
            if k.lower() not in {"content-length", "host", "connection"}
        }
        with urlopen(
            Request(request.url, data=request.post_data_buffer, headers=headers, method="POST"),
            timeout=10,
        ) as response:
            calls.append(response.status)
        route.abort()

    page.route("**/account/verify/", lose_response)
    page.locator("#id_code").fill("01234" if correct else "99999")
    expect(page.locator("[data-otp-retry]")).to_be_visible()
    assert calls == [200]

    def state():
        challenge = OtpChallenge.objects.get()
        return (
            challenge.attempts,
            challenge.consumed_at is not None,
            User.objects.count(),
            MergeReceipt.objects.count(),
            list(CartItem.objects.values_list("quantity", flat=True)),
        )

    expected = (0, True, 1, 1, [1]) if correct else (1, False, 0, 0, [])
    assert orm(state) == expected
    assert {c["name"]: c["value"] for c in page.context.cookies()} == {
        c["name"]: c["value"] for c in old_cookies
    }
    page.unroute("**/account/verify/")
    page.locator("[data-otp-retry]").click()
    if correct:
        expect(page).to_have_url(site + reverse("accounts:sign_in"))
        expect(page.locator(".desktop-logout")).to_have_count(0)
        assert orm(state) == expected
    else:
        expect(page.locator("#id_code")).to_be_visible()
        page.locator("#id_code").fill("01234")
        expect(page.locator(".desktop-logout")).to_be_attached()
        assert orm(state) == (1, True, 1, 1, [1])


@pytest.mark.parametrize("delay_store", [False, True])
def test_cart_htmx_failure_recovery(page, site, orm, delay_store):
    from apps.catalog.models import Category
    from tests.test_storefront import make_product

    def seed():
        category = Category.objects.create(name="حلقه", slug="rings")
        product, _ = make_product(category, "browser-ring", stock=5)
        return product.slug

    slug = orm(seed)
    page.goto(site + f"/product/{slug}/")
    held = []
    if delay_store:
        page.route("**/storefront/store.js*", lambda route: held.append(route))
    page.locator("[data-detail-purchase] button").click()
    expect(page.locator("#desktop-cart-count")).to_have_text("۱")
    form = page.locator("[data-auto-quantity]")
    if delay_store:
        expect(form.locator("[data-shopping-step='1']")).to_be_disabled()
        expect(form.locator("[data-enhancement-fallback]")).to_be_visible()
        expect(form.locator("input[name=quantity]")).to_be_editable()
        assert len(held) == 1
        held[0].continue_()
    expect(form).to_have_attribute("data-cart-ready", "true")
    page.locator("[data-shopping-step='1']").click()
    expect(page.locator("#desktop-cart-count")).to_have_text("۲")
    expect(form.locator("[data-shopping-step='1']")).to_be_enabled()
    calls = []

    def fail(route):
        calls.append(route.request.headers.get("hx-request"))
        route.abort()

    page.route("**/cart/remove/", fail)
    page.locator("form[action$='/remove/'] button").click()
    expect(page.locator("[data-shopping-transport-error]")).to_be_visible()
    assert calls == ["true"]
    expect(page.locator("#desktop-cart-count")).to_have_text("۲")
    page.unroute("**/cart/remove/")
    page.locator("form[action$='/remove/'] button").click()
    expect(page.locator("#desktop-cart-count")).to_have_text("۰")
    expect(page.locator("#mobile-cart-count")).to_have_text("۰")


def test_variant_selection_latest_response(page, site, orm):
    from apps.catalog.models import (
        Attribute,
        AttributeValue,
        Category,
        Product,
        ProductImage,
        Variant,
    )
    from apps.catalog.services import save_variant, set_status

    def seed():
        category = Category.objects.create(name="حلقه", slug="rings")
        attribute = Attribute.objects.create(name="رنگ")
        a = AttributeValue.objects.create(attribute=attribute, name="طلایی")
        b = AttributeValue.objects.create(attribute=attribute, name="نقره‌ای")
        product = Product.objects.create(
            primary_category=category,
            slug="variable-browser",
            title="انگشتر",
            kind=Product.Kind.VARIABLE,
        )
        product.variation_attributes.add(attribute)
        first = save_variant(Variant(product=product, price=100, stock=3), [a])
        second = save_variant(Variant(product=product, price=200, stock=4), [b])
        ProductImage.objects.create(product=product, file="catalog/test.webp", cover=True)
        set_status(product.pk, Product.Status.PUBLISHED)
        return product.slug, first.pk, second.pk

    slug, first_id, second_id = orm(seed)
    page.goto(site + f"/product/{slug}/")
    # Deliberately ignore abort only for the selection fetch to model a late response.
    page.evaluate("""() => {
        const original = window.fetch;
        window.fetch = (url, options) => String(url).includes('/selection/')
            ? original(url, {...options, signal: undefined}) : original(url, options);
    }""")
    outstanding = []
    page.route("**/selection/?*", lambda route: outstanding.append(route))
    with page.expect_request(lambda r: f"variant={first_id}" in r.url):
        page.locator("#variant").select_option(str(first_id))
    expect(page.locator("[data-detail-purchase] button")).to_be_disabled()
    with page.expect_request(lambda r: f"variant={second_id}" in r.url):
        page.locator("#variant").select_option(str(second_id))
    expect(page.locator("[data-detail-purchase] button")).to_be_disabled()
    assert len(outstanding) == 2
    outstanding[1].fulfill(response=outstanding[1].fetch())
    expect(page.locator("[data-detail-purchase] input[name=variant]")).to_have_value(str(second_id))
    expect(page.locator("[data-detail-purchase] button")).to_be_enabled()
    with page.expect_response(lambda r: f"variant={first_id}" in r.url):
        outstanding[0].fulfill(response=outstanding[0].fetch())
    # Drain the delivered fetch response and its microtasks before inspecting state.
    page.evaluate(
        "() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))"
    )
    expect(page.locator("[data-detail-purchase] input[name=variant]")).to_have_value(str(second_id))
    expect(page.locator("#detail-price")).to_contain_text("۲۰۰")
    page.locator("[data-detail-purchase] button").click()
    expect(page.locator("[data-auto-quantity] input[name=variant]")).to_have_value(str(second_id))


def test_live_server_orm_with_playwright_driver(site, orm):
    """Exercise integration without requiring the Chromium executable."""
    import asyncio
    from urllib.request import urlopen

    from django.db import connection
    from playwright.sync_api import sync_playwright

    from apps.catalog.models import Category
    from tests.test_storefront import make_product

    assert connection.vendor == "postgresql"
    with sync_playwright():
        assert asyncio.get_running_loop().is_running()

        def seed():
            category = Category.objects.create(name="حلقه", slug="rings")
            product, _ = make_product(category, "driver-smoke")
            return product.slug

        slug = orm(seed)
        with urlopen(site + f"/product/{slug}/", timeout=5) as response:
            assert response.status == 200
        assert orm(lambda: Category.objects.filter(slug="rings").exists())
    assert Category.objects.filter(slug="rings").exists()


def test_pending_quantity_blocks_htmx_mutation(page, site, orm):
    from apps.catalog.models import Category
    from tests.test_storefront import make_product

    def seed():
        category = Category.objects.create(name="حلقه", slug="rings")
        return make_product(category, "queued-ring", stock=5)[0].slug

    page.goto(site + f"/product/{orm(seed)}/")
    page.locator("[data-detail-purchase] button").click()
    expect(page.locator("#desktop-cart-count")).to_have_text("۱")
    pending = []
    removals = []

    def hold_first(route):
        if not pending:
            pending.append(route)
        else:
            route.continue_()

    page.route("**/cart/update/", hold_first)
    page.on("request", lambda r: removals.append(r) if r.url.endswith("/cart/remove/") else None)
    plus = page.locator("[data-shopping-step='1']")
    expect(page.locator("[data-auto-quantity]")).to_have_attribute("data-cart-ready", "true")
    with page.expect_request("**/cart/update/"):
        plus.click()
    plus.click()
    page.locator("form[action$='/remove/'] button").click()
    expect(page.locator("[data-quantity-status]")).to_contain_text("صبر کنید")
    assert not removals
    assert len(pending) == 1
    # Resolve the held request before removing its handler. Unrouting can
    # automatically release a route whose callback has already returned.
    with page.expect_response(lambda r: r.url.endswith("/cart/update/")):
        pending[0].continue_()
    expect(page.locator("#desktop-cart-count")).to_have_text("۳")
    expect(page.locator("#mobile-cart-count")).to_have_text("۳")
    expect(page.locator(".shopping-total dd")).to_contain_text("۳۰۰")
    page.unroute("**/cart/update/")
    page.locator("form[action$='/remove/'] button").click()
    expect(page.locator("#desktop-cart-count")).to_have_text("۰")
    assert len(removals) == 1


@pytest.mark.parametrize("expired", [True, False])
def test_otp_expired_or_exhausted(page, site, orm, expired):
    from django.conf import settings
    from django.utils import timezone

    start(page, site)
    if expired:
        orm(lambda: OtpChallenge.objects.update(expires_at=timezone.now()))
    else:
        orm(lambda: OtpChallenge.objects.update(attempts=settings.OTP_CHALLENGE_ATTEMPTS))
    with page.expect_response(
        lambda r: r.url.endswith("/account/verify/") and r.request.method == "POST"
    ):
        page.locator("#id_code").fill("٠١٢٣٤")
    status = page.locator("[data-otp-status]")
    expect(status).to_contain_text("زمان اعتبار" if expired else "تعداد تلاش")
    expect(status).to_have_attribute("role", "alert")
    assert orm(lambda: OtpChallenge.objects.get().consumed_at) is None
    assert orm(lambda: OtpChallenge.objects.get().attempts) == (
        0 if expired else settings.OTP_CHALLENGE_ATTEMPTS
    )


def test_no_js_shopping(browser, site, orm):
    from apps.catalog.models import Category
    from tests.test_storefront import make_product

    def seed():
        category = Category.objects.create(name="حلقه", slug="rings")
        return make_product(category, "fallback-ring", stock=5)[0].slug

    slug = orm(seed)
    context = browser.new_context(java_script_enabled=False)
    try:
        page = context.new_page()
        page.goto(site + reverse("catalog:category", args=["rings"]))
        page.goto(site + reverse("catalog:detail", args=[slug]))
        page.locator("[data-detail-purchase] button").click()
        expect(page.locator("#desktop-cart-count")).to_have_text("۱")
        page.locator("[data-auto-quantity] input[name=quantity]").fill("۲")
        page.locator("[data-auto-quantity] button[type=submit]").click()
        expect(page.locator("#desktop-cart-count")).to_have_text("۲")
        page.locator("form[action$='/save/'] button").click()
        expect(page.locator("form.account-form input[name=mobile]")).to_be_visible()
        # Preserve the pending intent and return destination from the real redirect.
        form = page.locator("form.account-form[method=post]")
        form.locator("input[name=mobile]").fill("09123456789")
        form.locator("button[type=submit]").click()
        page.locator("#id_code").fill("01234")
        page.locator("[data-otp-fallback]").click()
        expect(page.locator("form[action$='/restore/'] button")).to_be_visible()
        expect(page.locator("#desktop-cart-count")).to_have_text("۰")
        page.locator("form[action$='/restore/'] button").click()
        expect(page.locator("#desktop-cart-count")).to_have_text("۲")
        page.goto(site + reverse("catalog:detail", args=[slug]))
        page.locator(".favorite-form button").click()
        expect(page.locator("#desktop-favorite-count")).to_have_text("۱")
        page.locator(".favorite-form button").click()
        expect(page.locator("#desktop-favorite-count")).to_have_text("۰")
        page.goto(site + reverse("cart:page"))
        page.locator(".shopping-clear").click()
        page.locator("#main form[action$='/clear/'] a").click()
        expect(page.locator("#desktop-cart-count")).to_have_text("۲")
        page.locator(".shopping-clear").click()
        page.locator("#main form[action$='/clear/'] button").click()
        expect(page.locator("#desktop-cart-count")).to_have_text("۰")
    finally:
        context.close()


def test_keyboard_confirmation_reduced_motion(page, site):
    page.emulate_media(reduced_motion="reduce")
    start(page, site)
    page.locator("#id_code").fill("01234")
    logout = page.locator(".desktop-logout")
    expect(logout).to_be_visible()
    assert logout.evaluate("el => getComputedStyle(el).transitionDuration") == "0s"
    expect(logout).to_have_attribute("data-feedback-ready", "true")
    logout.focus()
    logout.press("Enter")
    dialog = page.locator("#customer-logout")
    expect(dialog).to_be_visible()
    expect(dialog.locator("[data-confirm-cancel]")).to_be_focused()
    page.keyboard.press("Escape")
    expect(dialog).not_to_be_visible()
    expect(logout).to_be_focused()


def test_otp_clipboard_and_pending_duplicate_events(page, site, orm):
    from urllib.parse import urlsplit

    start(page, site)
    origin = urlsplit(site)
    page.context.grant_permissions(
        ["clipboard-read", "clipboard-write"], origin=f"{origin.scheme}://{origin.netloc}"
    )
    pending = []
    calls = []

    def hold(route):
        calls.append(route.request.method)
        pending.append(route)

    page.route("**/account/verify/", hold)
    page.evaluate("navigator.clipboard.writeText('٩٩٩٩٩')")
    code = page.locator("#id_code")
    code.focus()
    with page.expect_request(lambda r: r.method == "POST" and r.url.endswith("/account/verify/")):
        code.press("ControlOrMeta+V")
    expect(page.locator("[data-otp-auto]")).to_have_attribute("aria-busy", "true")
    code.dispatch_event("input")
    code.dispatch_event("change")
    code.press("Enter")
    page.locator("[data-otp-auto]").dispatch_event("submit")
    assert calls == ["POST"]
    assert orm(lambda: OtpChallenge.objects.get().attempts) == 0
    pending[0].continue_()
    expect(page.locator("[data-otp-status]")).to_contain_text("معتبر نیست")
    assert calls == ["POST"]
    assert orm(lambda: OtpChallenge.objects.get().attempts) == 1
    page.unroute("**/account/verify/")
    code.fill("٠١٢٣٤")
    expect(page.locator(".desktop-logout")).to_be_attached()


def test_no_js_variable_selection(browser, site, orm):
    from apps.catalog.models import (
        Attribute,
        AttributeValue,
        Category,
        Product,
        ProductImage,
        Variant,
    )
    from apps.catalog.services import save_variant, set_status

    def seed():
        category = Category.objects.create(name="حلقه", slug="rings")
        attribute = Attribute.objects.create(name="رنگ")
        a = AttributeValue.objects.create(attribute=attribute, name="طلایی")
        b = AttributeValue.objects.create(attribute=attribute, name="نقره‌ای")
        product = Product.objects.create(
            primary_category=category,
            slug="fallback-variable",
            title="انگشتر",
            kind=Product.Kind.VARIABLE,
        )
        product.variation_attributes.add(attribute)
        available = save_variant(Variant(product=product, price=200, stock=3), [a])
        unavailable = save_variant(Variant(product=product, price=500, stock=0), [b])
        ProductImage.objects.create(product=product, file="catalog/test.webp", cover=True)
        set_status(product.pk, Product.Status.PUBLISHED)
        return product.slug, available.pk, available.sku, unavailable.pk

    slug, available, sku, unavailable = orm(seed)
    context = browser.new_context(java_script_enabled=False)
    try:
        page = context.new_page()
        url = site + reverse("catalog:detail", args=[slug])
        assert page.goto(url).status == 200
        select = page.get_by_label("انتخاب مدل")
        expect(select).to_be_visible()
        purchase = page.locator("[data-detail-purchase]")
        expect(purchase.locator("button")).to_be_disabled()
        select.select_option(str(unavailable))
        page.locator("[data-variant-form] [data-enhancement-fallback]").click()
        expect(page.locator("#detail-stock")).to_have_text("ناموجود برای خرید")
        expect(purchase.locator("button")).to_be_disabled()
        select.select_option(str(available))
        page.locator("[data-variant-form] [data-enhancement-fallback]").click()
        expect(page.locator("#detail-sku")).to_have_text(sku)
        expect(page.locator("#detail-price")).to_have_text("۲۰۰ تومان")
        expect(page.locator("#detail-stock")).to_have_text("موجود")
        expect(purchase.locator("input[name=variant]")).to_have_value(str(available))
        quantity = purchase.locator("input[name=quantity]")
        expect(quantity).to_be_visible()
        expect(quantity).to_have_attribute("max", "3")
        quantity.fill("4")
        purchase.locator("button").click()
        expect(quantity).to_have_value("4")
        expect(page.locator("#desktop-cart-count")).to_have_text("۰")
        quantity.fill("2")
        purchase.locator("button").click()
        expect(page.locator("[data-auto-quantity] input[name=variant]")).to_have_value(
            str(available)
        )
        expect(page.locator("#desktop-cart-count")).to_have_text("۲")
        expect(page.locator("#mobile-cart-count")).to_have_text("۲")
        expect(page.locator(".shopping-total dd")).to_contain_text("۴۰۰")
        assert page.goto(url + "?variant=0").status == 404
        page.goto(site + reverse("cart:page"))
        expect(page.locator("#desktop-cart-count")).to_have_text("۲")
    finally:
        context.close()


def test_pending_quantity_blocks_clear_cart(page, site, orm):
    from apps.catalog.models import Category
    from tests.test_storefront import make_product

    def seed():
        category = Category.objects.create(name="حلقه", slug="rings")
        return make_product(category, "clear-queued-ring", stock=5)[0].slug

    page.goto(site + f"/product/{orm(seed)}/")
    page.locator("[data-detail-purchase] button").click()
    expect(page.locator("#desktop-cart-count")).to_have_text("۱")
    expect(page.locator("[data-auto-quantity]")).to_have_attribute("data-cart-ready", "true")
    pending, updates, clears = [], [], []
    update_url = site + reverse("cart:action", args=["update"])
    clear_url = site + reverse("cart:action", args=["clear"])

    def track(request):
        if request.method == "POST":
            if request.url == update_url:
                updates.append(request)
            if request.url == clear_url:
                clears.append(request)

    page.on("request", track)
    page.route(update_url, lambda route: pending.append(route))
    with page.expect_request(update_url):
        page.locator("[data-shopping-step='1']").click()
    expect(page.locator("[data-auto-quantity]")).to_have_attribute("aria-busy", "true")
    page.locator(".shopping-clear").click()
    dialog = page.locator("#clear-cart")
    expect(dialog).to_be_visible()
    dialog.locator("button[type=submit]").click()
    expect(page.locator("[data-quantity-status]")).to_contain_text("صبر کنید")
    assert not clears
    assert len(pending) == len(updates) == 1
    with page.expect_response(lambda response: response.url == update_url) as response:
        pending[0].continue_()
    assert response.value.status == 302
    expect(page.locator("#desktop-cart-count")).to_have_text("۲")
    expect(page.locator("#mobile-cart-count")).to_have_text("۲")
    expect(page.locator(".shopping-total dd")).to_contain_text("۲۰۰")
    page.unroute(update_url)
    assert len(updates) == 1 and not clears
    page.locator(".shopping-clear").click()
    expect(dialog).to_be_visible()
    with page.expect_response(lambda response: response.url == clear_url) as response:
        dialog.locator("button[type=submit]").click()
    assert response.value.status == 302
    expect(page.locator(".shopping-empty")).to_be_visible()
    expect(page.locator("#desktop-cart-count")).to_have_text("۰")
    expect(page.locator("#mobile-cart-count")).to_have_text("۰")
    expect(page.locator(".shopping-total dd")).to_have_text("۰ تومان")
    assert len(clears) == len(updates) == 1


def test_checkout_no_js(browser, site, orm):
    from django.utils import timezone

    from apps.accounts.models import User
    from apps.catalog.models import Category
    from apps.shipping.models import City, Province, ProvinceRate
    from tests.test_orders import setup_customer
    from tests.test_storefront import make_product

    def seed():
        _, variant = make_product(
            Category.objects.create(name="حلقه", slug="rings"), "checkout-ring"
        )
        province = Province.objects.create(name="آزمایشی")
        city = City.objects.create(province=province, name="شهر")
        ProvinceRate.objects.create(province=province, fee=20)
        user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
        return setup_customer(user, variant, city).pk

    address = orm(seed)
    context = browser.new_context(java_script_enabled=False)
    try:
        page = context.new_page()
        page.goto(site + reverse("orders:start"))
        page.locator("form.account-form input[name=mobile]").fill("09123456789")
        page.locator("form.account-form button[type=submit]").click()
        page.locator("#id_code").fill("01234")
        page.locator("[data-otp-fallback]").click()
        page.locator("#main form button[type=submit]").click()
        page.locator(f"input[name=address][value='{address}']").check()
        page.locator("#main form button").click()
        page.locator("#main a.account-primary").click()
        for width in (320, 375, 390, 768, 1024, 1280, 1440, 1920):
            page.set_viewport_size({"width": width, "height": 900})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.locator("#main form button").click()
        expect(page.locator("#account-title")).to_contain_text("AWIM-ORD-")
        expect(page.locator("#desktop-cart-count")).to_have_text("۰")
        page.locator("#main noscript form button").click()
        expect(page.locator("#main")).to_contain_text("لغو شده")
    finally:
        context.close()


def test_checkout_review_retry_and_responsive(page, site, orm):
    from django.utils import timezone

    from apps.accounts.models import User
    from apps.catalog.models import Category
    from apps.shipping.models import City, Province, ProvinceRate
    from tests.test_orders import setup_customer
    from tests.test_storefront import make_product

    def seed():
        _, variant = make_product(Category.objects.create(name="حلقه", slug="rings"), "review-ring")
        province = Province.objects.create(name="آزمایشی")
        city = City.objects.create(province=province, name="شهر")
        ProvinceRate.objects.create(province=province, fee=20)
        user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
        return setup_customer(user, variant, city).pk

    address = orm(seed)
    start(page, site)
    page.locator("#id_code").fill("01234")
    expect(page.locator(".desktop-logout")).to_be_attached()

    def widths():
        for width in (320, 375, 390, 768, 1024, 1280, 1440, 1920):
            page.set_viewport_size({"width": width, "height": 900})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            expect(page.locator("#main")).to_be_visible()
            if page.locator(".shopping-summary").count():
                expect(page.locator(".shopping-summary")).to_be_visible()

    page.goto(site + reverse("orders:start"))
    widths()
    page.locator("#main form button[type=submit]").click()
    widths()
    page.locator(f"input[name=address][value='{address}']").check()
    page.locator("#main form button").click()
    widths()
    page.locator("#main a.account-primary").click()
    widths()
    old_token = page.locator("#main input[name=token]").input_value()
    orm(lambda: ProvinceRate.objects.update(fee=30))
    page.locator("#main form button").click()
    expect(page.locator("#main input[name=token]")).not_to_have_value(old_token)
    token = page.locator("#main input[name=token]").input_value()
    page.locator("#main form button").click()
    expect(page.locator("#account-title")).to_contain_text("AWIM-ORD-")
    destination = page.url
    widths()
    page.goto(site + reverse("orders:history"))
    widths()
    page.locator("#main a").filter(has_text="AWIM-ORD-").click()
    assert page.url == destination
    cancel = page.locator("[data-confirm-open='cancel-order']")
    expect(cancel).to_have_attribute("data-feedback-ready", "true")
    cancel.focus()
    page.keyboard.press("Enter")
    expect(page.locator("#cancel-order")).to_be_visible()
    page.keyboard.press("Escape")
    expect(page.locator("[data-confirm-open='cancel-order']")).to_be_focused()
    # Replay the captured confirmation through the authenticated browser API.
    csrf = page.locator("#cancel-order input[name=csrfmiddlewaretoken]").input_value()
    response = page.request.post(
        site + reverse("orders:checkout", args=["review"]),
        form={"token": token, "csrfmiddlewaretoken": csrf},
        headers={"Referer": destination},
    )
    assert response.url == destination


def _checkout_step(site, step):
    return site + reverse("orders:checkout", args=[step])


def _checkout_login(page, site):
    start(page, site)
    page.locator("#id_code").fill("01234")
    expect(page.locator(".desktop-logout")).to_be_attached()


def _checkout_seed(complete=True):
    from django.utils import timezone

    from apps.accounts.models import Address, User
    from apps.catalog.models import Category, Discount
    from apps.shipping.models import City, Province, ProvinceRate
    from tests.test_orders import setup_customer
    from tests.test_storefront import make_product

    product, variant = make_product(
        Category.objects.create(name="حلقه", slug="rings"), "checkout-fixture", price=1000, stock=5
    )
    Discount.objects.create(product=product, kind="fixed", value=100)
    province = Province.objects.create(name="استان آزمایشی اول")
    city = City.objects.create(province=province, name="شهر آزمایشی اول")
    other = Province.objects.create(name="استان آزمایشی دوم")
    other_city = City.objects.create(province=other, name="شهر آزمایشی دوم")
    ProvinceRate.objects.create(province=province, fee=50)
    user = User.objects.create_user("09123456789", mobile_verified_at=timezone.now())
    address = setup_customer(user, variant, city) if complete else None
    if address:
        address.is_default = True
        address.save(update_fields=["is_default"])
    foreign_owner = User.objects.create_user("09123456788")
    foreign = Address.objects.create(
        owner=foreign_owner,
        recipient="غیرمجاز",
        mobile=foreign_owner.mobile,
        city=city,
        postal_code="0123456789",
        street="نشانی غیرمجاز",
    )
    return dict(
        slug=product.slug,
        variant=variant.pk,
        user=user.pk,
        address=address.pk if address else None,
        province=province.pk,
        city=city.pk,
        other=other.pk,
        other_city=other_city.pk,
        foreign=foreign.pk,
    )


def _checkout_profile(page, site):
    page.goto(site + reverse("orders:start"))
    page.locator("#main form.account-form button[type=submit]").click()
    expect(page).to_have_url(_checkout_step(site, "address"))


def _checkout_address(page, site, address):
    page.locator(f"#main input[name=address][value='{address}']").check()
    page.locator("#main form button.account-primary").click()
    expect(page).to_have_url(_checkout_step(site, "shipping"))


def _checkout_review(page, site):
    page.locator("#main a.account-primary").click()
    expect(page).to_have_url(_checkout_step(site, "review"))
    expect(page.locator("#main input[name=token]")).to_be_attached()


def test_checkout_guest_authentication_and_profile(page, site, orm):
    from apps.accounts.models import User
    from apps.cart.models import CartItem

    data = orm(_checkout_seed, False)
    page.goto(site + reverse("catalog:detail", args=[data["slug"]]))
    purchase = page.locator("[data-detail-purchase]")
    quantity = page.locator("[data-enhanced-quantity]")
    expect(quantity.locator("#quantity")).to_be_visible()
    expect(quantity.locator("#quantity")).to_have_value("1")
    quantity.get_by_role("button", name="افزایش تعداد").click()
    expect(quantity.locator("#quantity")).to_have_value("2")
    expect(purchase.locator("input[name=quantity]")).to_have_value("2")
    purchase.locator("button").click()
    expect(page.locator("#desktop-cart-count")).to_have_text("۲")
    page.locator(".shopping-summary").get_by_role("link", name="ثبت سفارش").click()
    expect(page.locator("form.account-form input[name=mobile]")).to_be_visible()
    form = page.locator("form.account-form").filter(has=page.locator("input[name=mobile]"))
    form.locator("input[name=mobile]").fill("09123456789")
    form.locator("button[type=submit]").click()
    expect(page).to_have_url(site + reverse("accounts:verify"))
    page.locator("#id_code").fill("01234")
    expect(page).to_have_url(site + reverse("orders:start"))
    expect(page.locator(".desktop-logout")).to_be_attached()
    expect(page.locator("#desktop-cart-count")).to_have_text("۲")
    assert orm(lambda: list(CartItem.objects.values_list("variant_id", "quantity"))) == [
        (data["variant"], 2)
    ]
    assert orm(lambda: User.objects.get(pk=data["user"]).mobile_verified_at is not None)
    page.goto(site + reverse("admin:index"))
    expect(page.locator("form#login-form input[name=password]")).to_be_visible()
    page.goto(_checkout_step(site, "review"))
    expect(page).to_have_url(_checkout_step(site, "profile"))
    form = page.locator("#main form.account-form")
    expect(page.locator("#main")).to_contain_text("۰۹۱۲۳۴۵۶۷۸۹")
    assert form.locator("input[name=email]").get_attribute("required") is None
    for missing in ("first_name", "last_name"):
        form.locator("input[name=first_name]").fill("نام" if missing != "first_name" else "")
        form.locator("input[name=last_name]").fill("خانوادگی" if missing != "last_name" else "")
        form.evaluate("(form) => form.noValidate = true")
        form.locator("button[type=submit]").click()
        expect(form.locator("[role=alert]")).to_contain_text("این فیلد لازم است")
    form.locator("input[name=first_name]").fill("نام")
    form.locator("input[name=last_name]").fill("خانوادگی")
    form.locator("button[type=submit]").click()
    expect(page).to_have_url(_checkout_step(site, "address"))
    page.locator("nav[aria-label='مراحل سفارش']").get_by_text("اطلاعات مشتری").click()
    page.get_by_role("link", name="ویرایش اطلاعات مشتری").click()
    expect(form.locator("input[name=first_name]")).to_have_value("نام")
    expect(form.locator("input[name=last_name]")).to_have_value("خانوادگی")
    form.locator("button[type=submit]").click()
    page.goto(_checkout_step(site, "review"))
    expect(page).to_have_url(_checkout_step(site, "address"))


def test_checkout_address_create_edit_and_geography(page, site, orm):
    from apps.accounts.models import Address

    data = orm(_checkout_seed)
    _checkout_login(page, site)
    _checkout_profile(page, site)
    expect(page.locator(f"#main input[name=address][value='{data['address']}']")).to_be_checked()
    expect(page.locator(f"#main input[name=address][value='{data['foreign']}']")).to_have_count(0)
    page.locator("#main").get_by_role("link", name="افزودن نشانی").click()
    form = page.locator("#main form.account-form")
    recovery = form.locator("[data-city-recovery]")
    expect(recovery).to_be_hidden()
    expect(recovery).to_be_disabled()
    form.locator("[name=recipient]").press("Enter")
    expect(form.locator("[name=recipient]")).to_be_focused()
    assert form.locator("[name=recipient]").evaluate("e => e.validity.valueMissing")
    form.locator("[name=recipient]").fill("گیرنده آزمایشی")
    form.locator("[name=mobile]").fill("٠٩١٢٣٤٥٦٧٨٩")
    form.locator("[name=street]").fill("خیابان فرضی")
    assert form.locator("button[type=submit]").first.get_attribute("class") == "account-primary"
    city_endpoint = site + reverse("accounts:cities", args=[data["province"]])
    page.route(city_endpoint, lambda route: route.fulfill(status=503, body="Unavailable"))
    try:
        with page.expect_response(lambda response: response.url == city_endpoint) as failed:
            form.locator("[name=province]").select_option(str(data["province"]))
        assert failed.value.status == 503
        expect(recovery).to_be_visible()
        expect(recovery).to_be_enabled()
        expect(form.locator("[data-city-status]")).to_contain_text("دریافت شهرها ممکن نشد")
        expect(form.locator("[name=city]")).to_be_disabled()
        with page.expect_navigation() as refreshed:
            recovery.click()
        assert refreshed.value.request.method == "POST"
        assert refreshed.value.status == 200
        expect(form.locator("[name=recipient]")).to_have_value("گیرنده آزمایشی")
        expect(form.locator("[name=province]")).to_have_value(str(data["province"]))
        expect(recovery).to_be_hidden()
        expect(recovery).to_be_disabled()
    finally:
        page.unroute(city_endpoint)
    expect(form.locator(f"[name=city] option[value='{data['city']}']")).to_have_count(1)
    form.locator("[name=city]").select_option(str(data["city"]))
    form.locator("[name=province]").select_option(str(data["other"]))
    expect(form.locator(f"[name=city] option[value='{data['other_city']}']")).to_have_count(1)
    expect(form.locator(f"[name=city] option[value='{data['city']}']")).to_have_count(0)
    form.locator("[name=city]").select_option(str(data["other_city"]))
    form.locator("[name=postal_code]").fill("۱۲۳")
    form.locator("button.account-primary[type=submit]").click()
    expect(form.locator("[role=alert]")).to_contain_text("کد پستی باید ده رقم باشد")
    expect(form.locator("[name=city]")).to_have_value(str(data["other_city"]))
    form.locator("[name=postal_code]").fill("۰۱۲۳۴۵۶۷۸۹")
    form.locator("[name=is_default]").check()
    form.locator("[name=postal_code]").press("Enter")
    expect(page).to_have_url(_checkout_step(site, "address"))
    pk, postal, mobile = orm(
        lambda: (
            Address.objects.filter(owner_id=data["user"], is_default=True)
            .values_list("pk", "postal_code", "mobile")
            .get()
        )
    )
    assert (postal, mobile) == ("0123456789", "09123456789")
    expect(page.locator(f"#main input[name=address][value='{pk}']")).to_be_checked()
    page.locator(f"#main a[href='{reverse('orders:address_edit', args=[pk])}']").click()
    expect(form.locator("[name=province]")).to_have_value(str(data["other"]))
    expect(form.locator("[name=city]")).to_have_value(str(data["other_city"]))
    form.locator("[name=street]").fill("نشانی ویرایش شده")
    form.locator("[name=postal_code]").fill("٠١٢٣٤٥٦٧٨٩")
    form.locator("button.account-primary[type=submit]").click()
    expect(page).to_have_url(_checkout_step(site, "address"))
    expect(page.locator("#main")).to_contain_text("نشانی ویرایش شده")
    assert orm(lambda: Address.objects.get(pk=pk).postal_code) == "0123456789"
    assert page.goto(site + reverse("orders:address_edit", args=[data["foreign"]])).status == 404


@pytest.mark.parametrize(
    "scenario,fee",
    [("province", 50), ("city", 30), ("free", 0), ("disabled", None), ("missing", None)],
)
def test_checkout_shipping_review(page, site, orm, scenario, fee):
    from apps.catalog.templatetags.storefront import toman
    from apps.orders.models import Order
    from apps.shipping.models import CityRate, ProvinceRate

    data = orm(_checkout_seed)
    if scenario == "city":
        orm(lambda: CityRate.objects.create(city_id=data["city"], fee=30).pk)
    elif scenario == "free":
        orm(lambda: ProvinceRate.objects.update(free_threshold=900))
    elif scenario == "disabled":
        orm(lambda: CityRate.objects.create(city_id=data["city"], fee=30, enabled=False).pk)
    elif scenario == "missing":
        orm(lambda: ProvinceRate.objects.all().delete())
    _checkout_login(page, site)
    _checkout_profile(page, site)
    _checkout_address(page, site, data["address"])
    if fee is None:
        expect(page.locator("#main [role=alert]")).to_contain_text("ارسال به این مقصد")
        expect(page.locator("#main input[name=token]")).to_have_count(0)
    else:
        summary = page.locator(".shopping-summary")
        for label, value in (
            ("جمع کالاها", 1000),
            ("تخفیف", 100),
            ("ارسال", fee),
            ("مبلغ نهایی", 900 + fee),
        ):
            expect(summary).to_contain_text(f"{label}: {toman(value)} تومان")
        _checkout_review(page, site)
        expect(summary).to_contain_text(f"مبلغ نهایی: {toman(900 + fee)} تومان")
    assert orm(Order.objects.count) == 0


@pytest.mark.parametrize("change", ["price", "quantity", "address", "shipping", "availability"])
def test_checkout_stale_quote_reconfirmation(page, site, orm, change):
    from apps.accounts.models import Address
    from apps.cart.models import CartItem
    from apps.catalog.models import Variant
    from apps.orders.models import InventoryReservation, Order
    from apps.shipping.models import ProvinceRate

    data = orm(_checkout_seed)
    _checkout_login(page, site)
    _checkout_profile(page, site)
    _checkout_address(page, site, data["address"])
    _checkout_review(page, site)
    token = page.locator("#main input[name=token]")
    old = token.input_value()
    if change == "price":
        orm(lambda: Variant.objects.filter(pk=data["variant"]).update(price=1200))
    elif change == "quantity":
        orm(lambda: CartItem.objects.update(quantity=2))
    elif change == "address":
        orm(lambda: Address.objects.filter(pk=data["address"]).update(street="نشانی تازه"))
    elif change == "shipping":
        orm(lambda: ProvinceRate.objects.update(fee=70))
    else:
        orm(lambda: Variant.objects.filter(pk=data["variant"]).update(active=False))
    page.locator("#main form button.account-primary").click()
    if change == "availability":
        error = page.locator("#main .shopping-page .account-card > p[role=alert]")
        expect(error).to_be_visible()
        expect(error).to_have_text("این محصول در حال حاضر قابل خرید نیست.")
        expect(token).to_have_count(0)
        orm(lambda: Variant.objects.filter(pk=data["variant"]).update(active=True))
        page.goto(_checkout_step(site, "review"))
    else:
        expect(
            page.get_by_text("اطلاعات سفارش تغییر کرده است؛ دوباره بررسی کنید.").first
        ).to_be_visible()
        expected = {"price": "۱٬۱۵۰", "quantity": "۱٬۸۵۰", "shipping": "۹۷۰", "address": "۹۵۰"}[
            change
        ]
        expect(page.locator(".shopping-summary")).to_contain_text(expected)
        if change == "address":
            expect(page.locator("#main")).to_contain_text("نشانی تازه")
    assert orm(Order.objects.count) == orm(InventoryReservation.objects.count) == 0
    assert orm(lambda: list(CartItem.objects.values_list("variant_id", "quantity"))) == [
        (data["variant"], 2 if change == "quantity" else 1)
    ]
    expect(token).not_to_have_value(old)
    page.locator("#main form button.account-primary").click()
    expect(page.locator("#account-title")).to_contain_text("AWIM-ORD-")
    assert orm(Order.objects.count) == orm(InventoryReservation.objects.count) == 1
    assert orm(CartItem.objects.count) == 0


def _lifecycle_seed():
    from apps.cart.models import CartItem
    from apps.catalog.models import (
        Attribute,
        AttributeValue,
        Category,
        Discount,
        Product,
        ProductImage,
        Variant,
    )
    from apps.catalog.services import save_variant, set_status

    data = _checkout_seed()
    product = Product.objects.create(
        primary_category=Category.objects.get(slug="rings"),
        slug="lifecycle-variable",
        title="انگشتر آزمایشی",
        kind=Product.Kind.VARIABLE,
    )
    attribute = Attribute.objects.create(name="رنگ")
    value = AttributeValue.objects.create(attribute=attribute, name="طلایی")
    product.variation_attributes.add(attribute)
    variant = save_variant(Variant(product=product, price=1000, stock=5), [value])
    Discount.objects.create(product=product, kind="fixed", value=100)
    ProductImage.objects.create(product=product, file="catalog/test.webp", cover=True)
    set_status(product.pk, Product.Status.PUBLISHED)
    CartItem.objects.update(variant=variant)
    data["variant"] = variant.pk
    return data


def _lifecycle_review(page, site, orm):
    data = orm(_lifecycle_seed)
    _checkout_login(page, site)
    _checkout_profile(page, site)
    _checkout_address(page, site, data["address"])
    _checkout_review(page, site)
    return data


def _order_state():
    from apps.cart.models import CartItem, SavedItem
    from apps.orders.models import InventoryReservation, Order, OrderItem
    from apps.wishlist.models import WishlistItem

    return (
        list(Order.objects.values_list("pk", "total", "payment", "fulfillment")),
        list(OrderItem.objects.values_list("variant_id", "quantity", "original", "effective")),
        list(InventoryReservation.objects.values_list("variant_id", "quantity", "state")),
        list(CartItem.objects.values_list("variant_id", "quantity")),
        list(SavedItem.objects.values_list("variant_id", "quantity")),
        list(WishlistItem.objects.values_list("product_id", flat=True)),
    )


def _saved_shopping(data):
    from apps.cart.models import SavedItem
    from apps.catalog.models import Variant
    from apps.wishlist.models import WishlistItem

    SavedItem.objects.create(customer_id=data["user"], variant_id=data["variant"], quantity=1)
    WishlistItem.objects.create(
        customer_id=data["user"],
        product_id=Variant.objects.get(pk=data["variant"]).product_id,
    )


@pytest.mark.parametrize("lost", [False, True])
def test_order_lifecycle_duplicate_and_lost_response(page, site, orm, lost):
    from apps.accounts.models import Address
    from apps.catalog.models import Variant
    from apps.orders.models import Order

    data = _lifecycle_review(page, site, orm)
    orm(_saved_shopping, data)
    before = orm(_order_state)
    form = page.locator("#main form").filter(has=page.locator("input[name=token]"))
    token = form.locator("input[name=token]").input_value()
    csrf = form.locator("input[name=csrfmiddlewaretoken]").input_value()
    url = _checkout_step(site, "review")
    submitted = []

    def handle(route):
        if route.request.method != "POST":
            route.continue_()
            return
        response = route.fetch(max_redirects=0)
        submitted.append((response.status, response.headers["location"]))
        # Fetch completes server transaction before the original response is discarded.
        if lost:
            route.abort()
        else:
            route.fulfill(response=response)

    form.evaluate("""form => form.addEventListener('submit', () => {
        sessionStorage.setItem('checkout-pending', String(form.querySelector('button').disabled));
    })""")
    page.route(url, handle)
    if lost:
        with page.expect_event(
            "requestfailed", predicate=lambda r: r.url == url and r.method == "POST"
        ):
            form.get_by_role("button").click()
    else:
        form.get_by_role("button").dblclick()
        expect(page.locator("#account-title")).to_contain_text("AWIM-ORD-")
        assert page.evaluate("sessionStorage.getItem('checkout-pending')") == "true"
    assert len(submitted) == 1
    status, destination = submitted[0]
    assert status == 302
    state = orm(_order_state)
    assert len(state[0]) == 1
    assert state[1] == [(data["variant"], 1, 1000, 900)]
    assert state[2] == [(data["variant"], 1, "active")]
    assert state[3] == []
    assert state[4:] == before[4:]
    page.unroute(url)
    # Explicit retry with original token, even when cart is already converted.
    for _ in range(2):
        response = page.request.post(
            url, form={"token": token, "csrfmiddlewaretoken": csrf}, headers={"Referer": url}
        )
        assert response.url == site + destination
        assert orm(_order_state) == state
    page.goto(site + destination)
    reference, created, expiry = orm(
        lambda: (
            Order.objects.get().reference,
            Order.objects.get().created_at,
            Order.objects.get().expires_at,
        )
    )
    from apps.catalog.templatetags.storefront import fa_number
    from apps.orders.dates import jalali_datetime

    main = page.locator("#main")
    for value in (
        fa_number(reference),
        "گیرنده",
        "انگشتر آزمایشی",
        "رنگ: طلایی",
        "خیابان آزمایشی",
        "۰۹۱۲۳۴۵۶۷۸۹",
        "۱٬۰۰۰ تومان",
        "۹۰۰ تومان",
        "۹۵۰ تومان",
        "۵۰ تومان",
        "در انتظار پرداخت",
        "رزرو موجودی فعال",
        jalali_datetime(created),
        jalali_datetime(expiry),
    ):
        expect(main).to_contain_text(value)
    orm(lambda: Variant.objects.filter(pk=data["variant"]).update(price=2000))
    orm(lambda: Address.objects.filter(pk=data["address"]).update(street="نشانی جدید"))
    page.reload()
    expect(main).to_contain_text("۹۵۰ تومان")
    expect(main).to_contain_text("خیابان آزمایشی")
    expect(main).not_to_contain_text("نشانی جدید")


def _fixture_orders(data, count, *, foreign=False):
    import uuid

    from apps.accounts.models import Address, User
    from apps.cart.models import Cart, CartItem
    from apps.catalog.models import Variant
    from apps.orders.services import create_order, digest, review

    user = User.objects.get(pk=data["user"])
    address = data["address"]
    if foreign:
        address = data["foreign"]
        user = Address.objects.get(pk=address).owner
        user.first_name, user.last_name = "دیگر", "آزمایشی"
        from django.utils import timezone

        user.mobile_verified_at = timezone.now()
        user.save()
    Variant.objects.filter(pk=data["variant"]).update(stock=100)
    cart, _ = Cart.objects.get_or_create(customer=user)
    result = []
    for _ in range(count):
        CartItem.objects.get_or_create(
            cart=cart, variant_id=data["variant"], defaults={"quantity": 1}
        )
        order = create_order(user, address, uuid.uuid4(), digest(review(user, address)))
        result.append(order.pk)
    return result


def test_order_lifecycle_history_cancellation_and_expiration(page, site, orm, monkeypatch):
    from datetime import timedelta

    from django.utils import timezone

    from apps.cart.models import Cart, CartItem
    from apps.orders.models import InventoryReservation, Order
    from apps.orders.services import release

    data = orm(_checkout_seed)
    _checkout_login(page, site)
    history = site + reverse("orders:history")
    page.goto(history)
    expect(page.locator("#main")).to_contain_text("هنوز سفارشی ثبت نشده است.")
    ids = orm(_fixture_orders, data, 21)
    foreign = orm(_fixture_orders, data, 1, foreign=True)[0]
    page.reload()
    links = page.locator("#main a[href*='/orders/']").filter(has_text="AWIM-ORD-")
    assert links.count() == 20
    assert links.evaluate_all("(els) => els.map(e => e.getAttribute('href'))") == [
        reverse("orders:detail", args=[pk]) for pk in ids[:0:-1]
    ]
    page.locator("#main").get_by_role("link", name="بعدی").click()
    expect(links).to_have_count(1)
    links.click()
    expect(page).to_have_url(site + reverse("orders:detail", args=[ids[0]]))
    assert page.goto(site + reverse("orders:detail", args=[foreign])).status == 404
    page.goto(site + reverse("orders:detail", args=[ids[-1]]))
    orm(_saved_shopping, data)
    orm(
        lambda: (
            CartItem.objects.create(
                cart=Cart.objects.get(customer_id=data["user"]),
                variant_id=data["variant"],
                quantity=2,
            ).pk
        )
    )
    shopping = orm(_order_state)[3:]
    trigger = page.locator("[data-confirm-open='cancel-order']")
    trigger.click()
    dialog = page.locator("#cancel-order")
    expect(dialog).to_be_visible()
    dialog.get_by_role("button", name="انصراف").click()
    expect(dialog).not_to_be_visible()
    assert orm(lambda: Order.objects.get(pk=ids[-1]).fulfillment) == "pending"
    trigger.click()
    dialog.get_by_role("button", name="لغو سفارش").click()
    expect(page.locator("#main")).to_contain_text("لغو شده")
    expect(page.locator(".store-toasts")).to_contain_text("سفارش لغو شد.")
    expect(trigger).to_have_count(0)
    assert orm(lambda: InventoryReservation.objects.get(item__order_id=ids[-1]).state) == "released"
    assert orm(_order_state)[3:] == shopping
    csrf = page.context.cookies()
    # Repeated cancellation service safety is covered by existing backend tests;
    # repeat browser POST using token from a normal authenticated checkout form.
    page.goto(site + reverse("orders:start"))
    token = page.locator("#main form input[name=csrfmiddlewaretoken]").input_value()
    assert csrf
    response = page.request.post(
        site + reverse("orders:cancel", args=[ids[-1]]),
        form={"csrfmiddlewaretoken": token},
        headers={"Referer": page.url},
    )
    assert response.status == 200
    assert orm(lambda: Order.objects.get(pk=ids[-1]).history.count()) == 2
    expiry = orm(lambda: Order.objects.get(pk=ids[0]).expires_at)
    monkeypatch.setattr(timezone, "now", lambda: expiry + timedelta(seconds=1))
    page.goto(site + reverse("orders:detail", args=[ids[0]]))
    expect(page.locator("#main")).to_contain_text("رزرو منقضی شده است.")
    expect(trigger).to_have_count(0)
    assert orm(lambda: InventoryReservation.objects.get(item__order_id=ids[0]).state) == "active"
    orm(lambda: release(ids[0], expired=True).pk)
    page.reload()
    expect(page.locator("#main")).to_contain_text("منقضی شده")
    assert orm(_order_state)[3:] == shopping


def _staff_login(page, site, mobile):
    page.goto(site + reverse("admin:login"))
    form = page.locator("#login-form")
    form.locator("[name=username]").fill(mobile)
    form.locator("[name=password]").fill("test-password")
    form.locator("[type=submit]").click()
    expect(page).to_have_url(site + reverse("admin:index"))


def _staff_fixture():
    from django.contrib.auth.models import Permission

    from apps.accounts.models import User

    User.objects.create_superuser("09123456780", password="test-password")
    viewer = User.objects.create_user("09123456781", password="test-password", is_staff=True)
    viewer.user_permissions.add(
        *Permission.objects.filter(content_type__app_label="orders", codename__startswith="view_")
    )
    User.objects.create_user("09123456782", password="test-password", is_staff=True)


def test_order_admin_lifecycle_and_snapshots(page, site, orm, monkeypatch, settings):
    from datetime import timedelta

    from django.contrib import admin
    from django.utils import timezone

    from apps.accounts.models import Address
    from apps.catalog.models import Variant
    from apps.catalog.templatetags.storefront import fa_number
    from apps.orders.dates import jalali_datetime
    from apps.orders.models import InventoryReservation, Order
    from apps.orders.services import release

    data = orm(_lifecycle_seed)
    ids = orm(_fixture_orders, data, 3)
    orm(_staff_fixture)
    monkeypatch.setattr(admin.site._registry[Order], "list_per_page", 2)
    listing = site + reverse("admin:orders_order_changelist")
    assert page.goto(listing).status == 200
    expect(page.locator("#login-form")).to_be_visible()
    _staff_login(page, site, "09123456780")
    page.goto(listing)
    rows = page.locator("#result_list tbody tr")
    expect(rows).to_have_count(2)
    page.locator(".paginator a[href*='p=2']").click()
    expect(rows).to_have_count(1)
    page.goto(listing)
    reference, expiry = orm(
        lambda: (Order.objects.get(pk=ids[-1]).reference, Order.objects.get(pk=ids[-1]).expires_at)
    )
    for term in (reference, fa_number(reference), "09123456789"):
        page.locator("#searchbar").fill(term)
        page.locator("#changelist-search input[type=submit]").click()
        expect(rows).to_have_count(2 if term == "09123456789" else 1)
    page.goto(listing + "?active_reservation=yes&payment__exact=pending&fulfillment__exact=pending")
    expect(rows).to_have_count(2)
    from urllib.parse import parse_qs, urlsplit

    detail_path = reverse("admin:orders_order_change", args=[ids[-1]])
    # Django preserves the current changelist filters in the change-link query string.
    link = rows.get_by_role("link", name=fa_number(reference), exact=True)
    expect(link).to_have_count(1)
    expect(link).to_be_visible()
    href = urlsplit(link.get_attribute("href"))
    assert href.path == detail_path
    filters = parse_qs(parse_qs(href.query)["_changelist_filters"][0])
    assert filters == {
        "active_reservation": ["yes"],
        "payment__exact": ["pending"],
        "fulfillment__exact": ["pending"],
    }
    link.click()
    expect(page.locator("#content-main")).to_be_visible()
    assert urlsplit(page.url).path == detail_path
    assert parse_qs(urlsplit(page.url).query) == parse_qs(href.query)
    content = page.locator("#content-main")
    for label in (
        "اطلاعات سفارش",
        "اطلاعات مشتری",
        "آدرس ارسال",
        "اطلاعات مالی",
        "رزرو موجودی",
        "تاریخچه وضعیت سفارش",
        "گیرنده",
        "طلایی",
        "انگشتر آزمایشی",
        "خیابان آزمایشی",
        "۹۵۰",
        jalali_datetime(expiry),
    ):
        expect(content).to_contain_text(label)
    expect(content.locator("[name=payment], [name=total]")).to_have_count(0)
    orm(lambda: Variant.objects.filter(pk=data["variant"]).update(price=2000))
    orm(lambda: Address.objects.filter(pk=data["address"]).update(street="نشانی تازه"))
    page.reload()
    expect(content).to_contain_text("خیابان آزمایشی")
    expect(content).not_to_contain_text("نشانی تازه")
    content.locator("[name=notes]").fill("یادداشت آزمایشی")
    content.locator("[name=tracking]").fill("TEST-ONLY")
    content.locator("[name=_save]").click()
    expect(page.locator(".messagelist")).to_be_visible()
    assert orm(lambda: Order.objects.filter(pk=ids[-1]).values_list("notes", "tracking").get()) == (
        "یادداشت آزمایشی",
        "TEST-ONLY",
    )

    def action(name):
        page.goto(listing + "?q=" + reference)
        page.locator("#result_list input[name=_selected_action]").check()
        page.locator("select[name=action]").select_option(name)
        page.locator("button[name=index]").click()

    action("confirm_paid")
    expect(page.locator(".messagelist")).to_contain_text("تغییر وضعیت سفارش مجاز نیست.")
    assert orm(lambda: Order.objects.get(pk=ids[-1]).fulfillment) == "pending"
    from apps.payments.models import MockReceipt
    from apps.payments.services import initiate, verify

    settings.PAYMENT_MODE = "mock"

    def pay():
        order = Order.objects.get(pk=ids[-1])
        attempt = initiate(order.pk, order.customer)
        MockReceipt.objects.create(attempt=attempt, outcome="success")
        verify(attempt)

    orm(pay)
    for name, target in (
        ("confirm_paid", "confirmed"),
        ("process_paid", "processing"),
        ("ship_paid", "shipped"),
        ("deliver_paid", "delivered"),
    ):
        action(name)
        assert orm(lambda: Order.objects.get(pk=ids[-1]).fulfillment) == target
    assert orm(lambda: Order.objects.get(pk=ids[-1]).history.count()) == 6
    orm(lambda: release(ids[0], Order.objects.get(pk=ids[0]).customer).pk)
    page.goto(site + reverse("admin:orders_order_change", args=[ids[0]]))
    expect(content).to_contain_text("آزاد شده")
    monkeypatch.setattr(timezone, "now", lambda: expiry + timedelta(seconds=1))
    page.goto(site + reverse("admin:orders_order_change", args=[ids[1]]))
    expect(content).to_contain_text("منقضی شده (در انتظار آزادسازی)")
    assert orm(lambda: InventoryReservation.objects.get(item__order_id=ids[1]).state) == "active"
    page.goto(listing + "?active_reservation=yes")
    expect(rows).to_have_count(0)
    page.goto(site + reverse("admin:catalog_product_changelist") + "?q=lifecycle-variable")
    expect(page.locator("#result_list")).to_contain_text(
        "موجودی فیزیکی: 99 | رزرو فعال: 0 | موجودی قابل خرید: 99"
    )
    sku = orm(lambda: Variant.objects.get(pk=data["variant"]).sku)
    page.goto(site + reverse("admin:catalog_variant_changelist") + "?q=" + sku)
    expect(page.locator("#result_list .field-physical_units")).to_have_text("99")
    expect(page.locator("#result_list .field-reserved_units")).to_have_text("0")
    expect(page.locator("#result_list .field-available_units")).to_have_text("99")


def test_order_admin_browser_permissions(browser, site, orm):
    data = orm(_checkout_seed)
    pk = orm(_fixture_orders, data, 1)[0]
    orm(_staff_fixture)
    listing = site + reverse("admin:orders_order_changelist")
    detail = site + reverse("admin:orders_order_change", args=[pk])
    context = browser.new_context()
    try:
        page = context.new_page()
        _checkout_login(page, site)
        _staff_login(page, site, "09123456781")
        page.goto(listing)
        expect(page.locator("#result_list")).to_be_visible()
        expect(page.locator("select[name=action]")).to_have_count(0)
        page.goto(detail)
        expect(page.locator("#content-main")).to_contain_text("یادداشت‌های مدیریتی")
        expect(
            page.locator("[name=notes], [name=tracking], [name=payment], [name=_save]")
        ).to_have_count(0)
        csrf = page.locator("input[name=csrfmiddlewaretoken]").first.input_value()
        assert (
            page.request.post(
                detail,
                form={"csrfmiddlewaretoken": csrf, "notes": "forbidden"},
                headers={"Referer": detail},
            ).status
            == 403
        )
        page.goto(site + reverse("orders:history"))
        expect(page.locator("#main")).to_contain_text("AWIM-ORD-")
    finally:
        context.close()
    context = browser.new_context()
    try:
        page = context.new_page()
        _staff_login(page, site, "09123456782")
        assert page.goto(listing).status == 403
        assert page.goto(detail).status == 403
    finally:
        context.close()


@pytest.mark.parametrize("committed", [True, False])
def test_order_customer_navigation_recovery(page, site, orm, committed):
    from apps.catalog.templatetags.storefront import fa_number
    from apps.orders.models import Order

    data = _lifecycle_review(page, site, orm)
    orm(_saved_shopping, data)
    before = orm(_order_state)
    review_url = _checkout_step(site, "review")
    form = page.locator("#main form").filter(has=page.locator("input[name=token]"))
    old_token = form.locator("input[name=token]").input_value()
    expect(page.locator("#main")).to_contain_text("اگر پاسخ ثبت سفارش دریافت نشد")
    requests, responses = [], []

    def intercept(route):
        if route.request.method != "POST":
            route.continue_()
            return
        requests.append(route.request.method)
        if committed:
            response = route.fetch(max_redirects=0)
            responses.append(response.status)
        route.abort()

    page.route(review_url, intercept)
    with page.expect_event(
        "requestfailed", predicate=lambda r: r.url == review_url and r.method == "POST"
    ):
        form.get_by_role("button").click()
    assert requests == ["POST"]
    assert responses == ([302] if committed else [])
    state = orm(_order_state)
    assert len(state[0]) == int(committed)
    assert state[4:] == before[4:]
    if committed:
        assert state[1] == [(data["variant"], 1, 1000, 900)]
        assert state[2] == [(data["variant"], 1, "active")]
        assert state[3] == []
        original = orm(lambda: Order.objects.get(token=old_token).pk)
    else:
        assert state == before
    page.unroute(review_url)

    # Ordinary address-bar navigation to the review page the customer just used,
    # not a hidden token replay or a known order-detail identifier.
    page.goto(review_url)
    if not committed:
        expect(form.get_by_role("button")).to_be_enabled()
        expect(form.locator("input[name=token]")).not_to_have_value(old_token)
        form.get_by_role("button").click()
        expect(page.locator("#account-title")).to_contain_text("AWIM-ORD-")
        original = orm(lambda: Order.objects.get().pk)
        state = orm(_order_state)
        assert len(state[0]) == 1
        assert state[1] == [(data["variant"], 1, 1000, 900)]
        assert state[2] == [(data["variant"], 1, "active")]
        assert state[3] == []
    expect(page).to_have_url(site + reverse("orders:detail", args=[original]))
    reference = orm(lambda: Order.objects.get(pk=original).reference)
    expect(page.locator("#account-title")).to_contain_text(fa_number(reference))
    expect(page.locator("#main")).to_contain_text("۹۵۰ تومان")
    assert orm(lambda: Order.objects.get(pk=original).history.count()) == 1
    assert state[0][0][2:] == ("pending", "pending")
    assert state[4:] == before[4:]
    assert orm(_order_state) == state
    page.goto(review_url)
    expect(page).to_have_url(site + reverse("orders:detail", args=[original]))
    assert orm(_order_state) == state


_PHASE6_VIEWPORTS = (
    (320, 640),
    (375, 812),
    (390, 844),
    (768, 1024),
    (1024, 768),
    (1280, 800),
    (1440, 900),
    (1920, 1080),
)


def _measure_checkout(page, state):
    for width, height in _PHASE6_VIEWPORTS:
        page.set_viewport_size({"width": width, "height": height})
        stepper = page.locator(".checkout-stepper")
        if stepper.count():
            expect(stepper.locator("li")).to_have_count(6)
            expect(stepper.locator('[aria-current="step"]')).to_have_count(1)
            assert stepper.evaluate(
                """e => e.scrollWidth <= e.clientWidth &&
                getComputedStyle(e).direction === 'rtl' &&
                [...e.querySelectorAll('li')].every(li => li.getBoundingClientRect().width > 0)"""
            )
        metrics = page.evaluate("""() => {
          const visible = e => e.getClientRects().length &&
            getComputedStyle(e).visibility !== 'hidden';
          const rect = e => e.getBoundingClientRect();
          const main = document.querySelector('#main');
          const controls = [...main.querySelectorAll(
            'form input:not([type=hidden]), form select, form textarea, '+
            '.account-primary,.account-secondary,.account-danger,.button-danger,.checkout-address-choice'
          )].filter(visible);
          const bounds = [...main.querySelectorAll(
            '.account-card,.shopping-summary,form,dialog[open]')].filter(visible);
          return {overflow: document.documentElement.scrollWidth - innerWidth,
            rtl: getComputedStyle(main).direction,
            layout: [...main.querySelectorAll('.shopping-layout')].every(e => {
              const a=rect(e.children[0]), b=rect(e.children[1]);
              return innerWidth < 768 ? b.top >= a.bottom-1 : b.right <= a.left+1;
            }),
            contained: bounds.every(e => rect(e).left >= -1 && rect(e).right <= innerWidth+1),
            fields: controls.every(e => rect(e).width > 0 &&
              rect(e).left >= -1 && rect(e).right <= innerWidth+1),
            modal: [...main.querySelectorAll('dialog[open]')].every(e =>
              rect(e).top >= 0 && rect(e).bottom <= innerHeight),
            font: getComputedStyle(main).fontFamily};
        }""")
        print(f"RESPONSIVE {state} {width}x{height}: {metrics}")
        assert metrics["overflow"] <= 1 and metrics["contained"] and metrics["fields"]
        assert metrics["rtl"] == "rtl" and metrics["modal"] and metrics["layout"]
        for control in page.locator(
            "#main .account-primary:visible, #main .account-secondary:visible, "
            "#main .account-danger:visible, #main .button-danger:visible, "
            "#main .checkout-address-choice:visible"
        ).all():
            if state == "dialog" and not control.evaluate("e => !!e.closest('dialog')"):
                continue
            control.evaluate("e => e.scrollIntoView({block: 'center', inline: 'nearest'})")
            box = control.bounding_box()
            assert box and box["height"] >= 44 and box["width"] >= 44
            assert control.evaluate("""e => {
              const r=e.getBoundingClientRect(), hit=document.elementFromPoint(
                r.left+r.width/2, r.top+r.height/2);
              return hit && (hit===e || e.contains(hit));
            }"""), (state, width, control.inner_text())
        for target in page.locator(".mobile-nav a:visible").all():
            box = target.bounding_box()
            assert box and min(box["width"], box["height"]) >= 44


def test_phase6_responsive_matrix(page, site, orm):
    from apps.accounts.models import Address

    data = orm(_lifecycle_seed)
    orm(lambda: Address.objects.filter(pk=data["address"]).update(street="خیابان آزمایشی " * 8))
    _checkout_login(page, site)
    page.goto(site + reverse("orders:start"))
    _measure_checkout(page, "profile")
    page.locator("#main form.account-form button[type=submit]").click()
    _measure_checkout(page, "address")
    page.locator("#main").get_by_role("link", name="افزودن نشانی").click()
    _measure_checkout(page, "address-new")
    page.goto(site + reverse("orders:address_edit", args=[data["address"]]))
    _measure_checkout(page, "address-edit")
    page.goto(_checkout_step(site, "address"))
    _checkout_address(page, site, data["address"])
    _measure_checkout(page, "shipping")
    _checkout_review(page, site)
    _measure_checkout(page, "review")
    page.locator("#main form[data-confirm-form] button").click()
    expect(page.locator("#account-title")).to_contain_text("AWIM-ORD-")
    _measure_checkout(page, "confirmation")
    detail = page.url
    page.goto(site + reverse("orders:history"))
    _measure_checkout(page, "history")
    page.locator("#main a[href*='/orders/']").filter(has_text="AWIM-ORD-").click()
    expect(page).to_have_url(detail)
    _measure_checkout(page, "detail")
    cancel = page.locator("[data-confirm-open='cancel-order']")
    expect(cancel).to_have_attribute("data-feedback-ready", "true")
    cancel.click()
    expect(page.locator("#cancel-order")).to_be_visible()
    _measure_checkout(page, "dialog")


def test_phase6_keyboard_reduced_motion(page, site, orm):
    data = orm(_checkout_seed)
    page.emulate_media(reduced_motion="reduce")
    _checkout_login(page, site)
    page.goto(site + reverse("orders:start"))
    page.get_by_role("link", name="ویرایش اطلاعات مشتری").click()
    form = page.locator("#main form.account-form")
    first = form.locator("[name=first_name]")
    first.focus()
    assert first.evaluate("e => e.labels.length > 0")
    page.keyboard.press("Tab")
    expect(form.locator("[name=last_name]")).to_be_focused()
    page.keyboard.press("Tab")
    expect(form.locator("[name=email]")).to_be_focused()
    page.keyboard.press("Tab")
    submit = form.locator("button.account-primary[type=submit]")
    expect(submit).to_be_focused()
    assert submit.evaluate("e => getComputedStyle(e).outlineStyle !== 'none'")
    assert submit.evaluate("e => getComputedStyle(e).transitionDuration === '0s'")
    page.keyboard.press("Enter")
    expect(page).to_have_url(_checkout_step(site, "address"))
    radio = page.locator(f"#main input[name=address][value='{data['address']}']")
    radio.focus()
    page.keyboard.press("Space")
    expect(radio).to_be_checked()
    page.locator("#main form button.account-primary").focus()
    page.keyboard.press("Enter")
    page.locator("#main a.account-primary").focus()
    page.keyboard.press("Enter")
    expect(page).to_have_url(_checkout_step(site, "review"))
    page.locator("#main form[data-confirm-form] button").focus()
    page.keyboard.press("Enter")
    expect(page.locator("#account-title")).to_contain_text("AWIM-ORD-")
    trigger = page.locator("[data-confirm-open='cancel-order']")
    expect(trigger).to_have_attribute("data-feedback-ready", "true")
    trigger.focus()
    page.keyboard.press("Enter")
    dialog = page.locator("#cancel-order")
    expect(dialog.locator("[data-confirm-cancel]")).to_be_focused()
    for _ in range(4):
        page.keyboard.press("Tab")
        assert dialog.evaluate(
            "e => e.contains(document.activeElement) || document.activeElement === document.body"
        )
    page.keyboard.press("Escape")
    expect(trigger).to_be_focused()
    page.keyboard.press("Enter")
    dialog.get_by_role("button", name="لغو سفارش").focus()
    page.keyboard.press("Enter")
    expect(page.locator("#main")).to_contain_text("لغو شده")


def test_phase6_single_checkout_alert(page, site, orm):
    from apps.catalog.models import Variant
    from apps.orders.models import Order

    data = _lifecycle_review(page, site, orm)
    orm(lambda: Variant.objects.filter(pk=data["variant"]).update(active=False))
    page.locator("#main form[data-confirm-form] button").click()
    message = "این محصول در حال حاضر قابل خرید نیست."
    alert = page.locator("#main .account-card > p[role=alert]")
    expect(alert).to_have_text(message)
    expect(page.locator("[role=alert]").filter(has_text=message)).to_have_count(1)
    assert orm(Order.objects.count) == 0
    expect(alert).to_be_visible()


def test_phase6_no_js_guest_address_recovery(browser, site, orm):
    from apps.accounts.models import Address
    from apps.orders.models import Order

    data = orm(_checkout_seed, False)
    context = browser.new_context(java_script_enabled=False)
    try:
        page = context.new_page()
        page.goto(site + reverse("catalog:detail", args=[data["slug"]]))
        page.locator("[data-detail-purchase] button").click()
        page.locator(".shopping-summary").get_by_role("link", name="ثبت سفارش").click()
        page.locator("form.account-form input[name=mobile]").fill("09123456789")
        page.locator("form.account-form button[type=submit]").click()
        page.locator("#id_code").fill("01234")
        page.locator("[data-otp-fallback]").click()
        form = page.locator("#main form.account-form")
        expect(form.locator("[name=first_name]")).to_be_visible()
        form.locator("[name=first_name]").fill("نام")
        form.locator("[name=last_name]").fill("آزمایشی")
        form.locator("button.account-primary[type=submit]").click()
        page.locator("#main").get_by_role("link", name="افزودن نشانی").click()
        recovery = form.locator("[data-city-recovery]")
        expect(recovery).to_be_visible()
        expect(recovery).to_be_enabled()
        form.locator("[name=recipient]").press("Enter")
        expect(form.locator("[name=recipient]")).to_be_focused()
        assert form.locator("[name=recipient]").evaluate("e => e.validity.valueMissing")
        form.locator("[name=recipient]").fill("گیرنده آزمایشی")
        form.locator("[name=mobile]").fill("09123456789")
        form.locator("[name=street]").fill("نشانی آزمایشی")
        form.locator("[name=province]").select_option(str(data["province"]))
        form.locator("[data-city-recovery]").click()
        form.locator("[name=city]").select_option(str(data["city"]))
        form.locator("[name=postal_code]").fill("۱۲۳")
        form.locator("button.account-primary[type=submit]").click()
        expect(form.locator("[role=alert]")).to_contain_text("کد پستی باید ده رقم باشد")
        form.locator("[name=postal_code]").fill("۰۱۲۳۴۵۶۷۸۹")
        form.locator("[name=postal_code]").press("Enter")
        expect(page).to_have_url(_checkout_step(site, "address"))
        pk = orm(lambda: Address.objects.get(owner_id=data["user"]).pk)
        page.locator(f"#main a[href='{reverse('orders:address_edit', args=[pk])}']").click()
        form.locator("[name=street]").fill("نشانی ویرایش شده")
        form.locator("button.account-primary[type=submit]").click()
        _checkout_address(page, site, pk)
        _checkout_review(page, site)
        page.goto(_checkout_step(site, "review"))
        page.locator("#main form[data-confirm-form] button").click()
        expect(page.locator("#account-title")).to_contain_text("AWIM-ORD-")
        destination = page.url
        expect(page.locator("#main")).to_contain_text("نشانی ویرایش شده")
        page.goto(_checkout_step(site, "review"))
        expect(page).to_have_url(destination)
        page.goto(site + reverse("orders:history"))
        page.locator("#main a[href*='/orders/']").filter(has_text="AWIM-ORD-").click()
        expect(page).to_have_url(destination)
        page.locator("#main noscript form button").click()
        expect(page.locator("#main")).to_contain_text("لغو شده")
        assert orm(Order.objects.count) == 1
    finally:
        context.close()


def _keyboard_tab_to(page, target):
    for _ in range(60):
        if target.evaluate("e => e === document.activeElement"):
            assert target.evaluate("e => e.matches(':focus-visible')")
            return
        page.keyboard.press("Tab")
    pytest.fail("Keyboard target was not reached")


def _keyboard_replace(page, value):
    import sys

    page.keyboard.press("Meta+A" if sys.platform == "darwin" else "Control+A")
    page.keyboard.insert_text(value)


def _keyboard_field_error(field, text):
    expect(field).to_be_focused()
    expect(field).to_have_attribute("aria-invalid", "true")
    assert field.evaluate("e => e.labels.length > 0 && e.matches(':focus-visible')")
    assert field.evaluate(
        r"""(e, text) => e.getAttribute('aria-describedby').split(/\s+/).some(
        id => document.getElementById(id)?.textContent.includes(text))""",
        text,
    )


def _select_fixture_option_after_keyboard_focus(field, value):
    """Verify keyboard access, then programmatically select the native option."""
    expect(field).to_be_focused()
    assert field.evaluate("e => e.labels.length > 0 && e.matches(':focus-visible')")
    expect(field).to_be_enabled()
    assert value
    option = field.locator(f"option[value='{value}']")
    expect(option).to_have_count(1)
    expect(option).to_be_enabled()
    field.select_option(value)
    expect(field).to_have_value(value)
    expect(field).to_be_focused()


def test_phase6_keyboard_address_create_edit_functional_geography(page, site, orm):
    """Keyboard address workflow with programmatic native geography selection."""
    from apps.accounts.models import Address

    data = orm(_checkout_seed)
    _checkout_login(page, site)
    _checkout_profile(page, site)
    main = page.locator("#main")
    add = main.get_by_role("link", name="افزودن نشانی")
    _keyboard_tab_to(page, add)
    page.keyboard.press("Enter")
    form = main.locator("form.account-form")
    recipient = form.locator("[name=recipient]")
    _keyboard_tab_to(page, recipient)
    # Required native constraints are exercised without disabling validation.
    submit = form.locator("button.account-primary[type=submit]")
    _keyboard_tab_to(page, submit)
    page.keyboard.press("Enter")
    expect(recipient).to_be_focused()
    assert recipient.evaluate("e => e.validity.valueMissing")
    page.keyboard.insert_text("گیرنده آزمایشی")
    page.keyboard.press("Tab")
    mobile = form.locator("[name=mobile]")
    expect(mobile).to_be_focused()
    page.keyboard.insert_text("09123456789")
    page.keyboard.press("Tab")
    province = form.locator("[name=province]")
    city = form.locator("[name=city]")
    expect(province).to_be_focused()
    _select_fixture_option_after_keyboard_focus(province, str(data["province"]))
    selected = province.input_value()
    assert selected == str(data["province"])
    expect(city.locator(f"option[value='{data['city']}']")).to_have_count(1)
    expect(city.locator(f"option[value='{data['other_city']}']")).to_have_count(0)
    expect(city).to_be_enabled()
    expect(city).to_have_value("")
    expect(province).to_be_focused()
    page.keyboard.press("Tab")
    expect(city).to_be_focused()
    _select_fixture_option_after_keyboard_focus(city, str(data["city"]))
    assert city.input_value() == str(data["city"])
    page.keyboard.press("Tab")
    postal = form.locator("[name=postal_code]")
    expect(postal).to_be_focused()
    page.keyboard.insert_text("123")
    page.keyboard.press("Tab")
    street = form.locator("[name=street]")
    expect(street).to_be_focused()
    page.keyboard.insert_text("نشانی آزمایشی")
    page.keyboard.press("Tab")
    default = form.locator("[name=is_default]")
    expect(default).to_be_focused()
    page.keyboard.press("Space")
    page.keyboard.press("Tab")
    expect(submit).to_be_focused()
    page.keyboard.press("Enter")
    _keyboard_field_error(postal, "کد پستی باید ده رقم باشد")
    expect(recipient).to_have_value("گیرنده آزمایشی")
    expect(mobile).to_have_value("09123456789")
    expect(province).to_have_value(str(data["province"]))
    expect(city).to_have_value(str(data["city"]))
    expect(default).to_be_checked()
    expect(street).to_have_value("نشانی آزمایشی")
    _keyboard_replace(page, "۰۱۲۳۴۵۶۷۸۹")
    _keyboard_tab_to(page, submit)
    page.keyboard.press("Enter")
    expect(page).to_have_url(_checkout_step(site, "address"))
    pk = orm(lambda: Address.objects.get(owner_id=data["user"], is_default=True).pk)
    edit = main.locator(f"a[href='{reverse('orders:address_edit', args=[pk])}']")
    _keyboard_tab_to(page, edit)
    page.keyboard.press("Enter")
    expect(recipient).to_have_value("گیرنده آزمایشی")
    _keyboard_tab_to(page, province)
    previous_city = city.input_value()
    _select_fixture_option_after_keyboard_focus(province, str(data["other"]))
    expect(city.locator(f"option[value='{data['other_city']}']")).to_have_count(1)
    expect(city.locator(f"option[value='{previous_city}']")).to_have_count(0)
    expect(city).to_be_enabled()
    expect(city).to_have_value("")
    expect(province).to_be_focused()
    page.keyboard.press("Tab")
    expect(city).to_be_focused()
    _select_fixture_option_after_keyboard_focus(city, str(data["other_city"]))
    new_city = city.input_value()
    assert new_city != previous_city
    _keyboard_tab_to(page, street)
    _keyboard_replace(page, "نشانی ویرایش شده")
    _keyboard_tab_to(page, submit)
    page.keyboard.press("Enter")
    expect(page).to_have_url(_checkout_step(site, "address"))
    assert orm(
        lambda: (
            Address.objects.filter(pk=pk, owner_id=data["user"])
            .values_list("street", "postal_code", "city_id")
            .get()
        )
    ) == ("نشانی ویرایش شده", "0123456789", int(new_city))


def test_phase6_keyboard_profile_validation(page, site, orm):
    orm(_checkout_seed, False)
    _checkout_login(page, site)
    page.goto(site + reverse("orders:start"))
    form = page.locator("#main form.account-form")
    first = form.locator("[name=first_name]")
    last = form.locator("[name=last_name]")
    submit = form.locator("button[type=submit]")
    _keyboard_tab_to(page, submit)
    page.keyboard.press("Enter")
    expect(first).to_be_focused()
    assert first.evaluate("e => e.validity.valueMissing")
    page.keyboard.insert_text("نام")
    _keyboard_tab_to(page, submit)
    page.keyboard.press("Enter")
    expect(last).to_be_focused()
    assert last.evaluate("e => e.validity.valueMissing")
    page.keyboard.insert_text("خانوادگی")
    _keyboard_tab_to(page, first)
    _keyboard_replace(page, "   ")
    _keyboard_tab_to(page, submit)
    page.keyboard.press("Enter")
    _keyboard_field_error(first, "این فیلد لازم است")
    expect(last).to_have_value("خانوادگی")
    _keyboard_replace(page, "نام")
    _keyboard_tab_to(page, submit)
    page.keyboard.press("Enter")
    expect(page).to_have_url(_checkout_step(site, "address"))


@pytest.mark.parametrize("outcome", ["success", "failed", "cancelled", "pending"])
def test_phase7_mock_payment(page, site, orm, settings, outcome):
    from apps.orders.models import Order

    settings.PAYMENT_MODE = "mock"
    data = _lifecycle_review(page, site, orm)
    from apps.catalog.models import Variant

    stock = orm(lambda: Variant.objects.get(pk=data["variant"]).stock)
    page.locator("#main form").filter(has=page.locator("input[name=token]")).locator(
        "button[type=submit]"
    ).click()
    expect(page.locator("#account-title")).to_contain_text("AWIM-ORD-")
    page.get_by_role("button", name="پرداخت آزمایشی", exact=True).click()
    expect(page.locator("#account-title")).to_contain_text("درگاه آزمایشی")
    labels = {
        "success": "آزمایش پرداخت موفق",
        "failed": "آزمایش پرداخت ناموفق",
        "cancelled": "آزمایش لغو پرداخت",
        "pending": "آزمایش پاسخ نامشخص",
    }
    for width in (390, 1280):
        page.set_viewport_size({"width": width, "height": 844})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        for value, label in labels.items():
            button = page.get_by_role("button", name=label, exact=True)
            expect(button).to_be_visible()
            expect(button).to_be_enabled()
            expect(button).to_have_attribute("value", value)
            button.scroll_into_view_if_needed()
            assert button.bounding_box()["height"] >= 44
            button.click(trial=True)
    button = page.get_by_role("button", name=labels[outcome], exact=True)
    with page.expect_response(
        lambda r: r.request.method == "POST" and "/payments/mock/" in r.url
    ) as response:
        button.click()
    assert response.value.status == 302

    expect(page.locator("#account-title")).to_contain_text("AWIM-ORD-")
    assert (
        orm(lambda: Order.objects.get().payments.get().state)
        == {
            "success": "verified",
            "failed": "failed",
            "cancelled": "cancelled",
            "pending": "unknown",
        }[outcome]
    )
    quantity = orm(lambda: Order.objects.get().items.get().quantity)
    assert orm(lambda: Variant.objects.get(pk=data["variant"]).stock) == (
        stock - quantity if outcome == "success" else stock
    )
    assert orm(lambda: Order.objects.get().items.get().reservation.state) == (
        "consumed" if outcome == "success" else "active"
    )
    if outcome == "success":
        expect(page.get_by_text("پرداخت تأیید شد و سفارش با موفقیت ثبت گردید.")).to_be_visible()
    else:
        retry = page.get_by_role("button", name="پرداخت آزمایشی", exact=True)
        expect(retry).to_be_visible()
        old = orm(lambda: Order.objects.get().payments.get().pk)
        retry.click()
        expect(page.locator("#account-title")).to_contain_text("درگاه آزمایشی")
        assert orm(lambda: Order.objects.get().payments.count()) == (
            1 if outcome == "pending" else 2
        )
        assert (
            orm(lambda: Order.objects.get().payments.order_by("-pk").first().pk) == old
            if outcome == "pending"
            else orm(lambda: Order.objects.get().payments.order_by("-pk").first().pk) != old
        )


def test_phase7_history_and_stepper_navigation(page, site, orm):
    data = orm(_checkout_seed)
    _checkout_login(page, site)
    _checkout_profile(page, site)
    _checkout_address(page, site, data["address"])
    _checkout_review(page, site)
    page.locator(".checkout-stepper").get_by_role("link", name="اطلاعات مشتری", exact=False).click()
    expect(
        page.locator(".checkout-stepper").get_by_role("link", name="بازبینی سفارش")
    ).to_be_visible()
    page.locator(".checkout-stepper").get_by_role("link", name="بازبینی سفارش").click()
    page.locator("#main form[data-confirm-form] button").click()
    expect(page.locator("#account-title")).to_contain_text("AWIM-ORD-")
    expect(page.locator(".checkout-stepper a")).to_have_count(1)
    page.goto(site + reverse("orders:history"))
    for width in (390, 1440):
        page.set_viewport_size({"width": width, "height": 900})
        expect(page.locator(".order-history-table tbody tr")).to_have_count(1)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
    filters = page.locator(".order-history form.order-filters")
    filters.locator("select[name=payment]").select_option("paid")
    filters.get_by_role("button", name="جستجو", exact=True).click()
    expect(page.locator("#main")).to_contain_text("سفارشی مطابق جستجو یافت نشد.")
    filters.get_by_role("link", name="پاک کردن فیلترها", exact=True).click()
    expect(page.locator(".order-history-table tbody tr")).to_have_count(1)


def test_phase8_review_lifecycle(page, site, orm, settings):
    from apps.accounts.models import User
    from apps.orders.models import Order
    from apps.reviews.models import Review

    settings.PAYMENT_MODE = "mock"
    _lifecycle_review(page, site, orm)
    page.locator("#main form[data-confirm-form] button").click()
    page.get_by_role("button", name="پرداخت آزمایشی", exact=True).click()
    page.get_by_role("button", name="آزمایش پرداخت موفق", exact=True).click()

    order_id = orm(lambda: Order.objects.get(payment="paid", fulfillment="pending").pk)
    page.goto(site + reverse("orders:detail", args=[order_id]))
    page.locator("#main").get_by_role("link", name="ثبت یا ویرایش نظر", exact=False).click()
    form = page.locator(".review-form")
    form.locator("input[value='5']").focus()
    page.keyboard.press("Space")
    form.get_by_role("button", name="ارسال نظر", exact=True).click()
    expect(page.locator("#submitted")).to_be_visible()

    def seed_staff():
        review = Review.objects.get()
        User.objects.create_superuser("09123456777", password="test-password")
        return review.pk, review.product.slug

    review_id, slug = orm(seed_staff)
    page.goto(site + reverse("catalog:detail", args=[slug]))
    expect(page.locator("#reviews")).to_contain_text("هنوز امتیازی ثبت نشده است.")
    _staff_login(page, site, "09123456777")
    admin_url = site + reverse("admin:review_moderate", args=[review_id])
    page.goto(admin_url)
    page.locator("#content").get_by_role("button", name="تأیید", exact=True).click()
    reply_form = page.locator("#content form").filter(has=page.locator("textarea[name=reply]"))
    reply_form.locator("textarea[name=reply]").fill("پاسخ آزمایشی")
    reply_form.get_by_role("button", name="ثبت پاسخ", exact=True).click()
    page.goto(site + reverse("catalog:detail", args=[slug]))
    expect(page.locator("#reviews")).to_contain_text("پاسخ آزمایشی")
    detail_url = page.url
    review_section = page.locator("#reviews")
    review_section.get_by_label("فیلتر امتیاز").select_option("1")
    expect(review_section.locator("#review-results")).to_contain_text(
        "نظری مطابق این فیلتر یافت نشد."
    )
    expect(review_section.locator(".review-average")).to_be_visible()
    assert page.url == detail_url
    review_section.get_by_label("فیلتر امتیاز").select_option("5")
    expect(review_section.locator("#review-results")).to_contain_text("پاسخ آزمایشی")
    for width in (390, 1280):
        page.set_viewport_size({"width": width, "height": 900})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
    page.locator("#reviews").get_by_role("link", name="ویرایش نظر", exact=True).click()
    form.locator("input[value='3']").check()
    form.get_by_role("button", name="ارسال نظر", exact=True).click()
    page.goto(site + reverse("catalog:detail", args=[slug]))
    expect(page.locator("#reviews .review-stars")).to_have_attribute("aria-label", "۵ ستاره")
    page.goto(admin_url)
    page.locator("#content").get_by_role("button", name="تأیید", exact=True).click()
    page.goto(site + reverse("catalog:detail", args=[slug]))
    expect(page.locator("#reviews .review-stars")).to_have_attribute("aria-label", "۳ ستاره")
    page.goto(site + reverse("reviews:history"))
    page.locator(".review-actions").get_by_role("link", name="پس گرفتن نظر", exact=True).click()
    page.locator("#main").get_by_role("button", name="تأیید پس گرفتن نظر", exact=True).click()
    page.goto(site + reverse("catalog:detail", args=[slug]))
    expect(page.locator("#reviews")).to_contain_text("هنوز امتیازی ثبت نشده است.")


def _phase8_history_seed():
    from apps.accounts.models import User
    from apps.catalog.models import Variant
    from tests.test_reviews import purchase_fixture

    data = _lifecycle_seed()
    user = User.objects.get(pk=data["user"])
    variant = Variant.objects.get(pk=data["variant"])
    purchase_fixture(user, variant, values=[["رنگ", "طلایی تاریخی"]])
    return variant.product_id, variant.product.slug


def test_phase8_review_no_javascript(browser, site, orm):
    product_id, slug = orm(_phase8_history_seed)
    context = browser.new_context(java_script_enabled=False)
    try:
        page = context.new_page()
        start(page, site, javascript=False)
        page.locator("#id_code").fill("01234")
        page.locator("[data-otp-fallback]").click()
        page.goto(site + reverse("reviews:history"))
        expect(page.locator(".review-product")).to_contain_text("طلایی تاریخی")
        expect(page.locator(".review-product")).to_contain_text("تاریخ تأیید پرداخت:")
        expect(page.locator(".review-product")).to_contain_text("تحویل سفارش:")
        page.locator(".review-product").get_by_role("link", name="ثبت نظر", exact=True).click()
        form = page.locator(".review-form")
        form.locator("input[value='4']").check()
        form.get_by_role("button", name="ارسال نظر", exact=True).click()
        expect(page.locator("#submitted")).to_be_visible()
        page.goto(site + reverse("catalog:detail", args=[slug]))
        expect(page.locator("#reviews")).to_contain_text("هنوز امتیازی ثبت نشده است.")
    finally:
        context.close()


def test_phase8_review_guest_visibility(page, site, orm):
    product_id, slug = orm(_phase8_history_seed)
    page.goto(site + reverse("catalog:detail", args=[slug]))
    expect(page.locator("#reviews").get_by_role("link", name="ثبت نظر درباره محصول")).to_have_count(
        0
    )
    page.goto(site + reverse("reviews:form", args=[product_id]))
    expect(page.locator(".review-form")).to_have_count(0)
    expect(page.locator("#id_mobile")).to_be_visible()


def test_phase8_review_history_pagination(page, site, orm):
    from apps.accounts.models import User
    from apps.catalog.models import Variant
    from apps.reviews.services import submit
    from tests.test_reviews import purchase_fixture
    from tests.test_storefront import make_product

    product_id, slug = orm(_phase8_history_seed)

    def seed():
        user = User.objects.get(mobile="09123456789")
        variant = Variant.objects.filter(product_id=product_id).get()
        for i in range(11):
            product, v = make_product(variant.product.primary_category, f"review-history-{i}")
            purchase_fixture(user, v)
            submit(user, product, 4)

    orm(seed)
    _checkout_login(page, site)
    page.goto(site + reverse("reviews:history"))
    for width in (390, 1280):
        page.set_viewport_size({"width": width, "height": 900})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
    expect(page.locator(".review-actions")).to_have_count(10)
    page.get_by_role("navigation", name="صفحه‌های نظرات").get_by_role("link", name="بعدی").click()
    expect(page.locator(".review-actions")).to_have_count(1)


@pytest.mark.parametrize("javascript", [True, False])
def test_awim_homepage_scene_controls_and_responsive_layout(browser, site, javascript):
    context = browser.new_context(java_script_enabled=javascript, reduced_motion="reduce")
    try:
        page = context.new_page()
        page.goto(site + reverse("home"))
        expect(page.locator('[data-motion-scene="tile"]')).to_have_count(8)
        expect(page.locator("html")).not_to_have_class("awim-interactive")
        home = reverse("catalog:department", args=["home"])
        expect(page.locator('[data-department="home"]')).to_have_attribute("href", home)
        for width in (320, 375, 390, 430, 768, 1024, 1440, 1920):
            page.set_viewport_size({"width": width, "height": 900})
            page.evaluate("async () => { await document.fonts.ready; }")
            if javascript:
                # The motion script measures the header on the next animation frame,
                # including in reduced-motion mode. Its height changes the hero size.
                page.wait_for_function(
                    """() => {
                        const header = document.querySelector('.glass-header');
                        const measured = document.documentElement.style
                            .getPropertyValue('--motion-header');
                        return parseFloat(measured) === header.getBoundingClientRect().height;
                    }"""
                )
            assert page.evaluate("document.documentElement.scrollWidth") == width
            if width <= 680:
                tiles = page.locator(".motion-departments [data-department]")
                # Read every rectangle in a single layout snapshot. Individual
                # bounding_box calls can straddle a resize or font-driven reflow.
                layout = tiles.evaluate_all(
                    """tiles => tiles.map(tile => ({
                        department: tile.dataset.department,
                        box: tile.getBoundingClientRect().toJSON(),
                        visible: getComputedStyle(tile).visibility === 'visible',
                    }))"""
                )
                assert [tile["department"] for tile in layout] == [
                    "home",
                    "electronics",
                    "fashion",
                    "jewelry",
                    "beauty",
                    "sports",
                    "bags",
                    "gifts",
                ]
                boxes = [tile["box"] for tile in layout]
                assert all(tile["visible"] for tile in layout)
                assert all(box["width"] > 0 and box["height"] > 0 for box in boxes)
                assert boxes[0]["width"] == boxes[7]["width"]
                for first, second in ((1, 2), (3, 4), (5, 6)):
                    assert boxes[first]["y"] == boxes[second]["y"], (width, layout)
                    assert abs(boxes[first]["width"] - boxes[second]["width"]) < 1
                    assert boxes[first]["x"] > boxes[second]["x"]
            header = page.locator(".site-nav")
            search = header.get_by_role("searchbox")
            expect(search).to_be_visible()
            for control in header.locator(".wordmark, summary:visible, .account-link").all():
                box = control.bounding_box()
                assert box and 0 <= box["x"] < box["x"] + box["width"] <= width

        choice = page.locator('[data-hero-choice="home"]')
        choice.focus()
        page.keyboard.press("Enter")
        expect(page.locator('[data-story="home"]')).to_be_visible()
        if javascript:
            expect(choice).to_have_attribute("aria-current", "true")
            page.locator('[data-hero-choice="brand"]').click()
        else:
            assert page.url.endswith(home)
            page.goto(site + reverse("home"))
        search = page.get_by_role("searchbox")
        search.fill("انگشتر")
        with page.expect_navigation():
            search.press("Enter")
        assert page.url.startswith(site + reverse("catalog:search") + "?q=")
    finally:
        context.close()


@pytest.mark.parametrize("language", ["fa", "en"])
@pytest.mark.parametrize(
    "key", ["electronics", "fashion", "jewelry", "beauty", "home", "sports", "bags", "gifts"]
)
def test_awim_motion_progress_reverses(browser, site, key, language):
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    try:
        page.goto(site + reverse("home"))
        if language == "en":
            page.locator(".desktop-language button[value=en]").click()
            expect(page.locator("html")).to_have_attribute("lang", "en")
        page.locator(f'[data-hero-choice="{key}"]').click()
        scene = f'[data-story="{key}"]'
        expect(page.locator(scene)).to_be_visible()
        expected = page.locator(scene + " [data-experience-at]").evaluate_all(
            "(layers) => layers.map(layer => layer.dataset.experienceAt)"
        )
        for path in (None, reverse("catalog:department", args=[key])):
            if path:
                page.goto(site + path)
            section = page.locator(scene)
            assert (
                section.locator("[data-experience-at]").evaluate_all(
                    "(layers) => layers.map(layer => layer.dataset.experienceAt)"
                )
                == expected
            )
            section.locator("[data-experience-at] img").evaluate_all(
                "(images) => Promise.all(images.map(image => image.decode()))"
            )
            metrics = section.evaluate("""element => ({
                start: scrollY + element.getBoundingClientRect().top -
                    parseFloat(getComputedStyle(element.firstElementChild).top),
                distance: element.offsetHeight - element.firstElementChild.offsetHeight
            })""")
            for progress in (0, 0.25, 0.50, 0.75, 1, 0.75, 0.50, 0.25, 0):
                page.evaluate(
                    "(top) => scrollTo({top, behavior: 'instant'})",
                    metrics["start"] + metrics["distance"] * progress,
                )
                page.wait_for_function(
                    """([selector, target]) =>
                        Math.abs(parseFloat(document.querySelector(selector).style
                            .getPropertyValue('--progress')) - target) < .035""",
                    arg=[scene, progress],
                )
    finally:
        page.close()


def test_awim_rapid_selection_and_history(browser, site):
    page = browser.new_page(viewport={"width": 390, "height": 844})
    delayed = []

    def delay_route(route):
        delayed.append(route)

    try:
        page.route("**/experiences/electronics/0*.webp", delay_route)
        page.goto(site + reverse("home"))
        page.locator('[data-hero-choice="electronics"]').click()
        expect(page.locator("[data-hero-content]")).to_have_attribute("aria-busy", "true")
        expect(page.locator("#awim-title")).to_be_visible()
        page.locator('[data-hero-choice="home"]').click()
        expect(page.locator('[data-story="home"]')).to_be_visible()
        for request in delayed:
            request.continue_()
        expect(page.locator('[data-story="home"]')).to_have_count(1)
        page.locator('[data-hero-choice="gifts"]').click()
        expect(page.locator('[data-story="gifts"]')).to_be_visible()
        page.go_back()
        expect(page.locator('[data-story="home"]')).to_be_visible()
        page.go_forward()
        expect(page.locator('[data-story="gifts"]')).to_be_visible()
    finally:
        page.close()


def test_phase_three_discovery_keyboard_and_cart_summary(page, site, orm):
    from apps.catalog.models import Category
    from tests.test_storefront import make_product

    def seed():
        department = Category.objects.create(slug="discovery", name="کالای آزمایشی")
        make_product(department, "phase-three-sony", title="هدفون Sony WH-CH520")

    orm(seed)
    page.goto(site + reverse("catalog:products"))
    search = page.locator("#store-search")
    search.fill("sony wh ch۵۲۰")
    suggestion = page.locator("[data-results] a", has_text="WH-CH520")
    expect(suggestion).to_be_visible()
    search.press("ArrowDown")
    expect(suggestion).to_be_focused()
    suggestion.press("Escape")
    expect(search).to_be_focused()
    expect(page.locator("[data-results]")).to_be_hidden()

    quick = page.locator("[data-store-panel]").first
    quick.click()
    dialog = page.locator("dialog.store-panel")
    expect(dialog).to_be_visible()
    expect(dialog.get_by_role("heading", name="هدفون Sony WH-CH520")).to_be_visible()
    page.keyboard.press("Escape")
    expect(dialog).to_be_hidden()
    expect(quick).to_be_focused()

    page.locator(".site-nav [data-store-panel-url]").click()
    expect(dialog.get_by_text("سبد خرید خالی است.")).to_be_visible()


def test_phase_three_mobile_sticky_and_mini_cart(page, site, orm):
    from apps.catalog.models import (
        Attribute,
        AttributeValue,
        Category,
        Product,
        ProductImage,
        Variant,
    )
    from apps.catalog.services import save_variant, set_status

    def seed():
        department = Category.objects.create(slug="comparison", name="کالای آزمایشی")
        color = Attribute.objects.create(name="رنگ")
        red = AttributeValue.objects.create(attribute=color, name="قرمز")
        blue = AttributeValue.objects.create(attribute=color, name="آبی")
        product = Product.objects.create(
            primary_category=department,
            slug="phase-three-mobile",
            title="محصول متغیر",
            kind=Product.Kind.VARIABLE,
        )
        product.variation_attributes.add(color)
        available = save_variant(Variant(product=product, price=800, stock=4), [red])
        sold_out = save_variant(Variant(product=product, price=900, stock=0), [blue])
        ProductImage.objects.create(
            product=product, file="catalog/test.webp", cover=True, alt="تصویر"
        )
        set_status(product.pk, Product.Status.PUBLISHED)
        return product.slug, str(available.pk), str(sold_out.pk)

    slug, available, sold_out = orm(seed)
    page.goto(site + reverse("catalog:products"))
    page.locator("[data-store-panel]").first.click()
    dialog = page.locator("dialog.store-panel")
    select = dialog.locator("[data-quick-variant] select")
    select.select_option(sold_out)
    expect(dialog.get_by_text("۹۰۰ تومان · ناموجود برای خرید")).to_be_visible()
    expect(dialog.locator("[data-single-purchase]")).to_have_count(0)
    select.select_option(available)
    expect(dialog.locator("[data-single-purchase]")).to_be_visible()
    page.keyboard.press("Escape")

    page.set_viewport_size({"width": 390, "height": 844})
    detail = site + reverse("catalog:detail", args=[slug])
    page.goto(detail)
    bar = page.locator("[data-mobile-purchase]")
    expect(bar).to_be_visible()
    page.locator("#variant").select_option(available)
    expect(bar.locator("[data-mobile-price]")).to_have_text("۸۰۰ تومان")
    page.locator("#quantity").fill("2")
    bar.locator("[data-mobile-add]").click()
    expect(page.locator("#mobile-cart-count")).to_have_text("۲")

    page.set_viewport_size({"width": 1280, "height": 800})
    page.locator(".site-nav [data-store-panel-url]").click()
    expect(dialog.get_by_text("جمع سبد خرید: ۱٬۶۰۰ تومان")).to_be_visible()
    dialog.get_by_role("button", name="افزایش تعداد").click()
    expect(dialog.get_by_text("جمع سبد خرید: ۲٬۴۰۰ تومان")).to_be_visible()
    expect(page.locator("#desktop-cart-count")).to_have_text("۳")

    def fail_remove(route):
        route.abort()

    removal_pattern = "**/cart/remove/"
    page.route(removal_pattern, fail_remove)
    dialog.get_by_role("button", name="حذف", exact=True).click()
    expect(dialog.get_by_role("alert")).to_contain_text("نتیجهٔ به‌روزرسانی مشخص نیست")
    expect(page.locator("#desktop-cart-count")).to_have_text("۳")
    page.unroute(removal_pattern, fail_remove)
    dialog.get_by_role("button", name="بستن").click()
    page.locator(".site-nav [data-store-panel-url]").click()
    dialog.get_by_role("button", name="حذف", exact=True).click()
    expect(dialog.get_by_text("سبد خرید خالی است.")).to_be_visible()
    expect(page.locator("#desktop-cart-count")).to_have_text("۰")


def test_bilingual_checkout_and_mobile_language_switch(page, site, orm, settings):
    from apps.orders.models import Order

    settings.PAYMENT_MODE = "mock"
    data = orm(_lifecycle_seed)
    page.goto(site + reverse("catalog:detail", args=["lifecycle-variable"]))
    expect(page.locator("html")).to_have_attribute("lang", "fa")
    page.locator(".desktop-language button[value=en]").click()
    expect(page.locator("h1")).to_contain_text("انگشتر آزمایشی")
    expect(page.locator("html")).to_have_attribute("lang", "en")
    start(page, site)
    expect(page.locator("html")).to_have_attribute("lang", "en")
    page.locator("#id_code").fill("01234")
    expect(page.locator(".desktop-logout")).to_be_attached()
    _checkout_profile(page, site)
    _checkout_address(page, site, data["address"])
    _checkout_review(page, site)
    page.locator(".desktop-language button[value=fa]").click()
    expect(page.locator("html")).to_have_attribute("lang", "fa")
    page.locator(".desktop-language button[value=en]").click()
    expect(page.locator("html")).to_have_attribute("lang", "en")
    expect(page.locator("html")).to_have_attribute("dir", "ltr")
    page.locator("#main form").filter(has=page.locator("input[name=token]")).locator(
        "button[type=submit]"
    ).click()
    page.get_by_role("button", name="Test payment", exact=True).click()
    page.locator("button[value=success]").click()
    expect(
        page.get_by_text("Payment was confirmed and the order was placed successfully.")
    ).to_be_visible()
    assert orm(lambda: Order.objects.get().payment) == "paid"
    assert orm(lambda: Order.objects.get().items.get().variant_id) == data["variant"]
    page.set_viewport_size({"width": 390, "height": 844})
    page.locator(".category-menu > summary").click()
    page.locator(".category-menu button[value=fa]").click()
    expect(page.locator("html")).to_have_attribute("lang", "fa")
    expect(page.locator("html")).to_have_attribute("dir", "rtl")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")


@pytest.mark.parametrize("language", ["fa", "en"])
def test_awim_bilingual_header_resizing_and_localized_home(page, site, orm, language):
    from apps.catalog.models import Product
    from apps.wishlist.models import WishlistItem

    def seed():
        data = _checkout_seed()
        WishlistItem.objects.create(
            customer_id=data["user"], product=Product.objects.get(slug=data["slug"])
        )

    orm(seed)
    page.set_viewport_size({"width": 1440, "height": 900})
    page.goto(site + reverse("home"))
    if language == "en":
        page.locator(".desktop-language button[value=en]").click()
    expect(page.locator("html")).to_have_attribute("lang", language)
    capture_phase6(page, "home-" + language)
    home_label = "Home" if language == "en" else "خانه"
    expect(page.locator('[data-hero-choice="brand"]')).to_have_text(home_label)
    expect(page.locator(".footer-brand img")).to_have_attribute(
        "src", f"/static/awim/brand/logos/horizontal-{language}-dark.svg"
    )
    header = page.locator(".site-nav")
    search = header.locator(".search-box")
    desktop_selector = header.locator(".desktop-language")
    menu_selector = header.locator(".menu-language")
    menu = header.locator(".category-menu")
    summary = header.locator(".category-menu > summary")

    widths = sorted(
        set(range(320, 1921, 40))
        | {
            375,
            390,
            419,
            420,
            421,
            479,
            480,
            481,
            574,
            575,
            576,
            640,
            766,
            767,
            768,
            820,
            838,
            839,
            840,
            912,
            1024,
            1099,
            1100,
            1101,
            1200,
            1280,
            1360,
            1361,
            1438,
            1439,
            1440,
            1441,
            1536,
            1600,
            1920,
        }
    )

    def measure(width):
        page.set_viewport_size({"width": width, "height": 900})
        page.evaluate("document.fonts.ready")
        state = header.evaluate("""header => {
            const measure = selector => [...header.querySelectorAll(selector)]
                .filter(el => el.getClientRects().length && el.checkVisibility())
                .map(el => el.getBoundingClientRect().toJSON());
            return {
                header: header.getBoundingClientRect().toJSON(),
                brand: measure('.header-brand-navigation')[0],
                controls: measure('.header-shopping-controls')[0],
                search: measure('.search-box')[0],
                logo: measure('.wordmark')[0],
                menu: measure('.category-menu > summary')[0],
                navigation: measure('.desktop-nav'),
                account: measure('.header-shopping-controls > .account-link'),
                logout: measure('.desktop-logout'),
                language: measure('.desktop-language'),
                menuLanguage: measure('.menu-language button'),
                pageWidth: document.documentElement.scrollWidth,
                viewport: innerWidth
            };
        }""")
        diagnostic = (language, width, state)
        assert bool(state["navigation"]) == (width >= 1440), diagnostic
        assert bool(state["language"]) == (width >= 840), diagnostic
        assert not state["menuLanguage"], diagnostic
        assert len(state["account"]) == 3, diagnostic
        assert state["search"]["width"] >= 144, diagnostic
        assert state["pageWidth"] <= width + 1, diagnostic
        controls = [
            state["logo"],
            state["menu"],
            *state["navigation"],
            *state["account"],
            *state["logout"],
            *state["language"],
        ]
        centers = [box["y"] + box["height"] / 2 for box in controls]
        assert max(centers) - min(centers) <= 1, diagnostic
        for box in controls + [state["search"]]:
            assert state["header"]["left"] <= box["left"], diagnostic
            assert box["right"] <= state["header"]["right"], diagnostic
            assert box["width"] > 0 and box["height"] > 0, diagnostic

        def before(first, second):
            return (
                first["right"] <= second["left"]
                if language == "en"
                else first["left"] >= second["right"]
            )

        assert before(state["logo"], state["menu"]), diagnostic
        assert all(
            before(first, second) for first, second in zip(state["account"], state["account"][1:])
        ), diagnostic
        if state["language"]:
            assert before(state["account"][-1], state["language"][0]), diagnostic
        if width <= 575:
            assert state["search"]["top"] >= max(box["bottom"] for box in controls), diagnostic
            assert before(state["brand"], state["controls"]), diagnostic
        else:
            assert abs(state["search"]["y"] + state["search"]["height"] / 2 - centers[0]) <= 1, (
                diagnostic
            )
            assert before(state["brand"], state["search"]), diagnostic
            assert before(state["search"], state["controls"]), diagnostic

    for width in widths + list(reversed(widths)):
        measure(width)

    # Real search and populated authenticated badges use isolated fixtures.
    _checkout_login(page, site)
    page.goto(site + reverse("home"))
    digit = "1" if language == "en" else "۱"
    expect(header.locator("#desktop-cart-count")).to_have_text(digit)
    expect(header.locator("#desktop-favorite-count")).to_have_text(digit)
    for width in widths:
        measure(width)
    page.set_viewport_size({"width": 820, "height": 900})
    search.locator("input").fill("انگشتر")
    expect(search.locator("[data-results] a").first).to_be_visible()
    search.locator("input").press("ArrowDown")
    expect(search.locator("[data-results] a").first).to_be_focused()
    page.keyboard.press("Escape")
    expect(search.locator("input")).to_be_focused()
    summary.click()
    expect(menu_selector).to_be_visible()
    expect(desktop_selector).not_to_be_visible()
    summary.click()

    # Start a fresh document and reach the menu from the normal Tab sequence.
    page.set_viewport_size({"width": 390, "height": 900})
    page.goto(site + reverse("home"))

    # Capture actual native menu transitions and focus, including changes delivered
    # after resize. Do not record user input or change the browser's focus behavior.
    page.evaluate("""() => {
        const menu = document.querySelector('.site-nav .category-menu');
        const describe = el => el && ({
            tag: el.tagName, id: el.id, className: el.getAttribute('class'),
            label: el.getAttribute('aria-label'),
            language: el.matches('button[name=language]') ? el.value : null
        });
        const state = () => ({
            language: document.documentElement.lang,
            viewport: [innerWidth, innerHeight],
            open: menu.open,
            expanded: menu.querySelector('summary').getAttribute('aria-expanded'),
            active: describe(document.activeElement),
            activeLanguage: document.activeElement?.closest('.menu-language')
                ? 'menu' : document.activeElement?.closest('.desktop-language')
                    ? 'desktop' : null,
            activeVisible: document.activeElement?.checkVisibility()
        });
        const events = [];
        const record = kind => events.push({kind, ...state()});
        menu.addEventListener('toggle', () => record('toggle'));
        document.addEventListener('focusin', () => record('focusin'));
        document.addEventListener('keydown', event => {
            if (['Tab', 'Enter', ' ', 'Escape'].includes(event.key)) record(event.key);
        }, true);
        for (const width of [1439, 1100, 839, 575]) {
            matchMedia('(max-width: ' + width + 'px)').addEventListener(
                'change', () => record('media:' + width));
        }
        window.headerKeyboardDiagnostics = {state, events};
    }""")

    def tab_to(locator, *, within_menu=False):
        trace = []
        for step in range(21):
            state = locator.evaluate("""el => {
                const diagnostics = window.headerKeyboardDiagnostics;
                const visible = node => ({
                    display: getComputedStyle(node).display,
                    visibility: getComputedStyle(node).visibility,
                    visible: node.checkVisibility()
                });
                return {
                    ...diagnostics.state(),
                    focused: el === document.activeElement,
                    target: visible(el),
                    menuLanguage: visible(document.querySelector('.site-nav .menu-language')),
                    desktopLanguage: visible(document.querySelector('.site-nav .desktop-language')),
                    targetTabIndex: el.tabIndex
                };
            }""")
            trace.append(state)
            if state["activeLanguage"]:
                assert state["activeVisible"], trace
                assert state["activeLanguage"] != "desktop", trace
                assert state["open"], trace
            # If a late event closes the menu, report the exact step instead
            # of tabbing through unrelated page controls.
            if state["focused"] or (within_menu and not state["open"]) or step == 20:
                break
            page.keyboard.press("Tab")
        events = page.evaluate("window.headerKeyboardDiagnostics.events")
        expect(locator, f"Keyboard sequence: {trace}; native events: {events}").to_be_focused()
        if within_menu:
            expect(menu).to_have_js_property("open", True)

    tab_to(summary)
    page.keyboard.press("Enter")
    expect(menu).to_have_js_property("open", True)
    expect(menu_selector).to_be_visible()
    expect(menu_selector.locator(f"button[value={language}]")).to_have_attribute(
        "aria-pressed", "true"
    )
    other = "fa" if language == "en" else "en"
    button = menu_selector.locator(f"button[value={other}]")
    tab_to(button, within_menu=True)
    page.set_viewport_size({"width": 912, "height": 900})
    expect(desktop_selector).to_be_visible()
    expect(menu_selector).not_to_be_visible()
    expect(menu).to_have_js_property("open", False)
    expect(summary).to_be_focused()
    page.set_viewport_size({"width": 390, "height": 900})
    expect(desktop_selector).not_to_be_visible()
    expect(summary).to_be_focused()
    page.keyboard.press("Enter")
    expect(menu).to_have_js_property("open", True)
    expect(menu_selector).to_be_visible()
    tab_to(button, within_menu=True)
    page.keyboard.press("Escape")
    expect(menu).to_have_js_property("open", False)
    expect(summary).to_be_focused()
    page.keyboard.press("Space")
    expect(menu).to_have_js_property("open", True)
    expect(menu_selector).to_be_visible()
    tab_to(button, within_menu=True)
    page.keyboard.press("Enter")
    expect(page.locator("html")).to_have_attribute("lang", other)
    summary.click()
    menu.locator(".menu-categories > summary").click()
    department_url = reverse("catalog:department", args=["electronics"])
    menu.locator(f'a[href="{department_url}"]').click()
    expect(page).to_have_url(site + department_url)
    expect(page.locator("html")).to_have_attribute("lang", other)
    expect(page.locator("main nav").first.locator("a").first).to_have_text(
        "Home" if other == "en" else "خانه"
    )


@pytest.mark.parametrize("language", ["fa", "en"])
@pytest.mark.parametrize("javascript", [True, False])
def test_awim_department_hero_direction_and_brand(browser, site, language, javascript):
    page = browser.new_page(
        viewport={"width": 1440, "height": 900},
        reduced_motion="reduce",
        java_script_enabled=javascript,
    )
    try:
        page.goto(site + reverse("home"))
        if language == "en":
            page.locator(".desktop-language button[value=en]").click()
        for key in (
            "electronics",
            "fashion",
            "jewelry",
            "beauty",
            "home",
            "sports",
            "bags",
            "gifts",
        ):
            page.goto(site + reverse("catalog:department", args=[key]))
            expect(page.locator("html")).to_have_attribute(
                "dir", "ltr" if language == "en" else "rtl"
            )
            expect(page.locator("main nav").first.locator("a").first).to_have_text(
                "Home" if language == "en" else "خانه"
            )
            expect(page.locator(".footer-brand img")).to_have_attribute(
                "src", f"/static/awim/brand/logos/horizontal-{language}-dark.svg"
            )
            story = page.locator(f'[data-story="{key}"]')
            for width in (320, 390, 640, 680, 681, 768, 1440):
                page.set_viewport_size({"width": width, "height": 900})
                page.evaluate("document.fonts.ready")
                art = story.locator(".awim-story-art")
                copy = story.locator(".awim-story-copy")
                expect(art).to_be_visible()
                expect(copy).to_be_visible()
                if javascript:
                    page.wait_for_function("""() => {
                        const header = document.querySelector('.glass-header');
                        const measured = parseFloat(getComputedStyle(document.documentElement)
                            .getPropertyValue('--motion-header'));
                        return Math.abs(measured - header.getBoundingClientRect().height) < 1;
                    }""")
                layout = story.evaluate("""story => ({
                    art: story.querySelector('.awim-story-art').getBoundingClientRect().toJSON(),
                    copy: story.querySelector('.awim-story-copy').getBoundingClientRect().toJSON(),
                    frame: story.querySelector('.awim-story-frame')
                        .getBoundingClientRect().toJSON(),
                    progress: getComputedStyle(story).getPropertyValue('--progress'),
                    rows: getComputedStyle(story.querySelector('.awim-story-frame'))
                        .gridTemplateRows
                })""")
                art_box, copy_box = layout["art"], layout["copy"]
                diagnostic = (key, width, language, javascript, layout)
                assert art_box["width"] > 0 and art_box["height"] > 0, diagnostic
                if width <= 680:
                    assert art_box["y"] < copy_box["y"], diagnostic
                    assert art_box["bottom"] <= copy_box["top"], diagnostic
                elif language == "en":
                    assert copy_box["right"] <= art_box["left"], diagnostic
                else:
                    # Preserve the approved RTL art inset and copy placement.
                    frame = layout["frame"]
                    assert frame, diagnostic
                    assert abs(art_box["x"] - frame["x"] - frame["width"] * 0.04) <= 1
                    assert art_box["x"] < copy_box["x"]
                    assert art_box["x"] + art_box["width"] < copy_box["x"] + copy_box["width"]
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                # A picture can still be switching sources after the layout has settled.
                # Decode the artwork for this viewport, never the previous request.
                artwork = art.locator("img").first
                expected_url = artwork.evaluate(
                    """img => {
                        const source = img.closest('picture')?.querySelector('source');
                        return source && matchMedia(source.media).matches
                            ? new URL(source.srcset, document.baseURI).href : img.src;
                    }"""
                )
                expect(artwork).to_have_js_property("currentSrc", expected_url)
                expect(artwork).to_have_js_property("complete", True)
                assert artwork.evaluate(
                    "image => image.decode().then(() => image.naturalWidth > 0)"
                )
    finally:
        page.close()


def test_product_readiness(page, site, orm):
    from apps.accounts.models import User
    from apps.catalog.models import Category, Product

    def seed():
        User.objects.create_superuser("09123456777", password="test-password")
        category = Category.objects.create(name="آزمایش", slug="sample")
        variable = Product.objects.create(
            title="متغیر", slug="variable", primary_category=category, kind="variable"
        )
        return str(category.pk), variable.pk

    category, variable = orm(seed)
    _staff_login(page, site, "09123456777")
    page.goto(site + reverse("admin:catalog_product_add"))
    panel = page.locator(".readiness")
    expect(panel).to_contain_text("راهنمای ثبت محصول")
    page.locator("#id_title").fill("نمونه")
    page.locator("#id_slug").fill("sample-product")
    page.locator("#id_primary_category").select_option(category)
    page.locator("#id_simple_price").fill("100")
    page.locator("#id_publication").select_option("draft")
    page.locator('[name="_continue"]').first.click()
    expect(panel).to_contain_text("موانع انتشار")
    expect(panel).to_contain_text("هشدار غیرمسدودکننده")
    expect(panel).to_contain_text("فقط اطلاعات ذخیره‌شده")
    page.locator("#id_title").fill("نمونه دوم")
    page.locator('[name="_continue"]').first.click()
    expect(page.locator("#id_title")).to_have_value("نمونه دوم")
    expect(page.locator("html")).to_have_attribute("dir", "rtl")
    for width in (1366, 390):
        page.set_viewport_size({"width": width, "height": 844})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert panel.evaluate("el => el.scrollWidth <= el.clientWidth")
    page.goto(site + reverse("admin:catalog_product_change", args=[variable]))
    expect(panel).to_contain_text(str(Product.Kind.VARIABLE.label))


@pytest.mark.parametrize("width", [390, 1366])
def test_product_lifecycle(page, site, orm, width, tmp_path):
    from django.contrib.auth.models import Permission

    from apps.accounts.models import User
    from apps.catalog.models import Category, Product
    from apps.catalog.services import set_status
    from tests.test_storefront import make_product

    def seed():
        user = User.objects.create_superuser("09123456777", password="test-password")
        category = Category.objects.create(name="دسته", slug="sample")
        p, _ = make_product(category, "first", title="کالای آزمایشی")
        other, _ = make_product(category, "second", publish=False)
        set_status(p.pk, "archived")
        return user.pk, p.pk, other.pk

    uid, pk, other = orm(seed)
    page.set_viewport_size({"width": width, "height": 900})
    _staff_login(page, site, "09123456777")
    url = site + reverse("admin:catalog_product_change", args=[pk])
    page.goto(url)
    panel = page.locator(".lifecycle")

    def button(label):
        return panel.get_by_role("button", name=label, exact=True)

    expect(page.locator("html")).to_have_attribute("dir", "rtl")
    expect(button("بازیابی به پیش‌نویس")).to_be_visible()
    expect(page.locator("#id_publication")).to_have_count(0)
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.screenshot(path=tmp_path / f"archived-{width}.png")
    button("بازیابی به پیش‌نویس").click()
    page.get_by_role("link", name="انصراف", exact=True).click()
    expect(page).to_have_url(url)
    button("بازیابی به پیش‌نویس").click()
    page.locator('button[name="confirm"]').click()
    expect(page.locator(".readiness")).to_contain_text("پیش‌نویس")
    expect(page.locator("#id_selling_enabled")).not_to_be_checked()
    title = page.locator("#id_title")
    title.fill("ویرایش")
    button("انتشار محصول").click()
    expect(title).to_have_value("ویرایش")
    expect(page.locator("#id_publication")).to_have_value("draft")
    panel.locator("input[name=discard]").check()
    button("انتشار محصول").click()
    expect(page.locator("#id_publication")).to_have_value("published")
    expect(title).to_have_value("کالای آزمایشی")
    panel.locator("input[name=discard]").check()
    button("بازگشت به پیش‌نویس").click()
    expect(page.locator("#id_publication")).to_have_value("draft")
    panel.locator("input[name=discard]").check()
    button("بایگانی محصول").click()
    page.locator('button[name="confirm"]').click()
    expect(button("بازیابی به پیش‌نویس")).to_be_visible()
    page.goto(site + reverse("admin:catalog_product_changelist"))
    menu = page.locator("select[name=action]").first
    expect(menu.locator("option:not([value=''])")).to_have_text(
        ["انتشار محصولات", "بازگشت به پیش‌نویس", "بایگانی محصولات", "حذف محصولات انتخاب‌شده"]
    )

    def draft(*keys):
        for key in keys:
            page.locator(f'input.action-select[value="{key}"]').check()
        menu.select_option("draft")
        page.locator("button[name=index]").first.click()

    draft(pk)
    expect(page.get_by_text("تأیید بازگشت محصولات به پیش‌نویس", exact=True)).to_be_visible()
    page.get_by_role("button", name="تأیید عملیات").click()
    feedback = page.locator(".messagelist")
    expect(feedback).to_contain_text("بازیابی از بایگانی ۱")
    orm(lambda: set_status(other, "published").pk)
    draft(other)
    expect(feedback).to_contain_text("بازگشت به پیش‌نویس ۱")

    def prepare():
        set_status(pk, "archived")
        set_status(other, "published")

    orm(prepare)
    draft(pk, other)
    expect(page.locator("#content")).to_contain_text("منتشرشده ۱")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.get_by_role("link", name="انصراف", exact=True).click()
    assert orm(lambda: list(Product.objects.order_by("pk").values_list("status", flat=True))) == [
        "archived",
        "published",
    ]
    draft(pk, other)
    page.get_by_role("button", name="تأیید عملیات").click()
    expect(feedback).to_contain_text("بازگشت به پیش‌نویس ۱")
    expect(feedback).to_contain_text("بازیابی از بایگانی ۱")

    def restrict():
        assert Product.objects.get(pk=pk).status == "draft"
        set_status(pk, "archived")
        user = User.objects.get(pk=uid)
        user.is_superuser = False
        user.save()
        user.user_permissions.add(Permission.objects.get(codename="view_product"))

    orm(restrict)
    page.goto(url)
    expect(page.locator(".readiness")).to_be_visible()
    expect(panel).to_have_count(0)

    def ordinary_staff():
        User.objects.get(pk=uid).user_permissions.add(
            Permission.objects.get(codename="change_product")
        )
        set_status(other, "published")

    orm(ordinary_staff)
    page.goto(site + reverse("admin:catalog_product_changelist"))
    draft(pk, other)
    expect(feedback).to_contain_text("بدون مجوز ۱")
    expect(feedback).to_contain_text("بازگشت به پیش‌نویس ۱")


@pytest.mark.parametrize("width", [390, 1366])
def test_authoring(page, site, orm, width):
    from apps.accounts.models import User
    from apps.catalog.models import Category
    from tests.test_storefront import make_product

    def setup():
        User.objects.create_superuser("09123456777", password="test-password")
        return make_product(
            Category.objects.create(name="گروه", slug="sample"), "example", publish=False
        )[0].pk

    pk = orm(setup)
    page.set_viewport_size({"width": width, "height": 900})
    _staff_login(page, site, "09123456777")
    page.goto(site + reverse("admin:catalog_product_change", args=[pk]))
    duplicate = page.get_by_text("ایجاد نسخه مشابه", exact=True).get_attribute("href")
    page.goto(site + page.get_by_text("پیش‌نمایش محصول", exact=True).get_attribute("href"))
    expect(page.locator("html")).to_have_attribute("dir", "rtl")
    expect(page.locator("[data-product-gallery]")).to_be_visible()
    page.get_by_text("English", exact=True).click()
    expect(page.locator("html")).to_have_attribute("dir", "ltr")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    capture_phase6(page, f"preview-{width}")
    page.goto(site + duplicate)
    page.locator('button[name="confirm"]').click()
    expect(page.locator("#id_publication")).to_have_value("draft")
    expect(page.locator("#id_selling_enabled")).not_to_be_checked()


@pytest.mark.parametrize("width", [390, 1280])
def test_operations_overview(page, site, orm, width):
    from apps.accounts.models import User

    orm(lambda: User.objects.create_superuser("09123456778", password="test-password"))
    page.set_viewport_size({"width": width, "height": 900})
    _staff_login(page, site, "09123456778")
    page.goto(site + reverse("operations"))
    expect(page.locator("h1")).to_contain_text("عملیات فروشگاه")
    capture_phase6(page, f"operations-{width}")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")


@pytest.mark.parametrize("width", [390, 1280])
def test_csv_confirmed_browser(page, site, orm, width):
    import csv
    from io import StringIO

    from apps.accounts.models import User
    from apps.catalog.models import Category, Product
    from apps.catalog.portability import FIELDS

    def setup():
        User.objects.create_superuser("09123456778", password="test-password")
        Category.objects.create(name="گروه", slug="test-csv")

    orm(setup)
    page.set_viewport_size({"width": width, "height": 900})
    _staff_login(page, site, "09123456778")
    page.goto(site + reverse("admin:catalog_product_csv"))
    buf = StringIO()
    writer = csv.DictWriter(buf, FIELDS)
    writer.writeheader()
    writer.writerow(
        dict(
            category="test-csv",
            kind="simple",
            sku="TEST-CSV",
            parent_sku="TEST-CSV",
            title="نمونه",
            slug="test-item",
            price=250,
            stock=2,
        )
    )
    page.locator("[name=catalog]").set_input_files(
        {"name": "items.csv", "mimeType": "text/csv", "buffer": buf.getvalue().encode()}
    )
    page.locator("[name=reason]").fill("آزمایش")
    page.get_by_text("پیش‌نمایش ورود اطلاعات", exact=True).click()
    expect(page.locator("button[name=confirm]")).to_be_visible()
    assert not orm(lambda: Product.objects.filter(slug="test-item").exists())
    capture_phase6(page, f"csv-{width}")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.locator("button[name=confirm]").click()
    expect(page.locator("#result_list")).to_be_visible()
    assert orm(
        lambda: Product.objects.filter(
            slug="test-item", status="draft", selling_enabled=False
        ).exists()
    )


def test_uncertain_initiation(page, site, orm, settings):
    from apps.payments.models import PaymentAttempt

    settings.PAYMENT_MODE = "mock"
    settings.MOCK_PAYMENT_REQUEST_TIMEOUT = True
    _lifecycle_review(page, site, orm)
    page.locator("#main form").filter(has=page.locator("input[name=token]")).locator(
        "button[type=submit]"
    ).click()
    page.get_by_role("button", name="پرداخت آزمایشی", exact=True).click()
    expect(page.locator("#main")).to_contain_text("درخواست پرداخت در حال بررسی است")
    page.reload()
    expect(page.locator('form[action*="/payments/start/"]')).to_have_count(0)
    assert orm(lambda: PaymentAttempt.objects.filter(state="unknown", authority=None).count()) == 1
