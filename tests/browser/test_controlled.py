"""Isolated PostgreSQL browser regressions; run explicitly with Playwright installed."""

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


def start(page, site):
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
        start(page, site)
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


def test_cart_htmx_failure_recovery(page, site, orm):
    from apps.catalog.models import Category
    from tests.test_storefront import make_product

    def seed():
        category = Category.objects.create(name="حلقه", slug="rings")
        product, _ = make_product(category, "browser-ring", stock=5)
        return product.slug

    slug = orm(seed)
    page.goto(site + f"/product/{slug}/")
    page.locator("[data-detail-purchase] button").click()
    expect(page.locator("#desktop-cart-count")).to_have_text("۱")
    page.locator("[data-shopping-step='1']").click()
    expect(page.locator("#desktop-cart-count")).to_have_text("۲")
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
        code.press("Meta+V")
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
