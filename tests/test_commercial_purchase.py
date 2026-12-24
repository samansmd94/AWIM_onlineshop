"""Connected synthetic commercial purchase through real application boundaries."""

import hashlib
import json
from io import StringIO
from unittest.mock import Mock

import pytest
from django.core.management import call_command
from django.db import connection
from django.test import Client
from django.urls import reverse
from django.utils.translation import gettext, override

from apps.accounts.models import User
from apps.cart.models import Cart, CartItem
from apps.catalog.models import (
    Attribute,
    AttributeValue,
    Category,
    CommercialChange,
    Discount,
    Product,
    ProductImage,
    Variant,
)
from apps.catalog.services import save_variant, set_status
from apps.orders.models import OperationalEvent, Order
from apps.orders.operations import report
from apps.payments.models import PaymentAttempt
from apps.payments.transport import production_transport
from apps.reviews.models import Review
from apps.shipping.models import City, CityRate, Province, ProvinceRate
from tests.test_kavenegar import CODE, MOBILE
from tests.test_kavenegar import provider as provider
from tests.test_orders import merchandise as merchandise
from tests.test_payments import purchase as purchase
from tests.test_shopping import act
from tests.test_storefront import make_product
from tests.test_zarinpal_production import AUTHORITY, MERCHANT
from tests.test_zarinpal_production import live_mock as live_mock


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("language", ["fa", "en"])
def test_connected_commercial_purchase(client, provider, settings, language):
    client.defaults["HTTP_X_FORWARDED_PROTO"] = "https"
    assert connection.vendor == "postgresql"
    settings.PAYMENT_MODE = "production"
    settings.PAYMENT_ALLOW_MOCK = False
    settings.ZARINPAL_NETWORK_ENABLED = True
    settings.ZARINPAL_MERCHANT_ID = MERCHANT
    settings.ZARINPAL_CALLBACK_URL = "https://shop.example.test/payments/callback/"
    settings.ZARINPAL_TRANSPORT = production_transport
    # Both providers share http.client; route only the two trusted hosts to mocks.
    wire = Mock()
    reply = wire.getresponse.return_value
    reply.status = 200
    factory, sms_wire, _ = provider

    def connect(host, **kwargs):
        assert not connection.in_atomic_block
        assert kwargs["context"].check_hostname
        return {"api.kavenegar.com": sms_wire, "payment.zarinpal.com": wire}[host]

    factory.side_effect = connect
    client.cookies["django_language"] = language
    category = Category.objects.create(name="دسته", slug="purchase-fixture")
    simple, simple_variant = make_product(category, "simple", stock=4)
    attribute = Attribute.objects.create(name="رنگ")
    value = AttributeValue.objects.create(attribute=attribute, name="آبی")
    product = Product.objects.create(
        primary_category=category, slug="variable", title="متغیر", kind="variable"
    )
    product.variation_attributes.add(attribute)
    variant = save_variant(Variant(product=product, price=200, stock=4), [value])
    ProductImage.objects.create(
        product=product, file="catalog/test.webp", cover=True, alt="آزمایشی"
    )
    set_status(product.pk, "published")
    Discount.objects.create(product=product, kind="fixed", value=20)
    user = User.objects.create_user(MOBILE, first_name="نام", last_name="خانوادگی")
    CartItem.objects.create(
        cart=Cart.objects.create(customer=user), variant=simple_variant, quantity=1
    )
    detail = client.get(reverse("catalog:detail", args=[product.slug]), {"variant": variant.pk})
    assert detail.status_code == 200 and detail.context["selected"]["price"] == 180
    assert act(client, "add", product=product.pk, variant=variant.pk, quantity=1).status_code == 302
    assert act(client, "update", variant=variant.pk, quantity=2).status_code == 302
    assert (
        act(client, "add", product=simple.pk, variant=simple_variant.pk, quantity=1).status_code
        == 302
    )
    assert client.get(reverse("cart:page")).context["units"] == 3
    target = reverse("orders:start")
    assert client.get(target).status_code == 302
    assert client.post(
        reverse("accounts:sign_in"), {"mobile": MOBILE, "next": target}
    ).url == reverse("accounts:verify")
    assert client.post(reverse("accounts:verify"), {"code": "99999"}).status_code == 200
    assert not Order.objects.exists() and not PaymentAttempt.objects.exists()
    assert client.post(reverse("accounts:verify"), {"code": CODE}).url == target
    assert sms_wire.request.call_count == 1
    assert dict(
        CartItem.objects.filter(cart__customer=user).values_list("variant_id", "quantity")
    ) == {variant.pk: 2, simple_variant.pk: 2}
    province = Province.objects.create(name="آزمایشی")
    city = City.objects.create(province=province, name="شهر")
    ProvinceRate.objects.create(province=province, fee=90)
    CityRate.objects.create(city=city, fee=50, free_threshold=600)
    address_url = reverse("orders:address_new")
    result = client.post(
        address_url,
        {
            "recipient": "گیرنده",
            "mobile": MOBILE,
            "province": province.pk,
            "city": city.pk,
            "postal_code": "0123456789",
            "street": "نشانی آزمایشی",
        },
    )
    assert result.status_code == 302
    address = user.addresses.get()
    assert (
        client.post(
            reverse("orders:checkout", args=["address"]), {"address": address.pk}
        ).status_code
        == 302
    )
    url = reverse("orders:checkout", args=["review"])
    response = client.get(url)
    quote = response.context["quote"]
    assert (quote["subtotal"], quote["discount"], quote["shipping"]["fee"], quote["total"]) == (
        600,
        40,
        50,
        610,
    )
    token = response.context["token"]
    for _ in range(2):
        assert client.post(url, {"token": token, "total": 1, "shipping_fee": 0}).status_code == 302
    order = Order.objects.get()
    assert order.total == 610 and order.items.count() == 2
    assert order.items.filter(reservation__state="active").count() == 2
    reply.read.return_value = json.dumps(
        {"data": {"code": 100, "authority": AUTHORITY}, "errors": []}
    ).encode()
    response = client.post(reverse("payments:start", args=[order.pk]))
    assert response.url == "https://payment.zarinpal.com/pg/StartPay/" + AUTHORITY
    attempt = order.payments.get()
    assert attempt.merchant_fingerprint == hashlib.sha256(MERCHANT.encode()).hexdigest()
    payload = json.loads(wire.request.call_args.kwargs["body"])
    assert payload["amount"] == 6100 and payload["currency"] == "IRR"
    assert payload["callback_url"] == settings.ZARINPAL_CALLBACK_URL
    callback = reverse("payments:callback")
    anonymous = Client(HTTP_X_FORWARDED_PROTO="https")
    if language == "en":
        reply.read.side_effect = TimeoutError
        assert anonymous.get(callback, {"Authority": AUTHORITY, "Status": "OK"}).status_code == 200
        attempt.refresh_from_db()
        assert attempt.state == "unknown"
        assert Order.objects.get().payment == "pending"
        with override(language):
            assert (
                gettext("The payment result is uncertain. Do not start a new payment.")
                in client.get(reverse("orders:detail", args=[order.pk])).content.decode()
            )
        reply.read.side_effect = None
        reply.read.return_value = json.dumps(
            {"data": {"code": 101, "ref_id": 456, "amount": 6100, "authority": AUTHORITY}}
        ).encode()
        call_command("reconcile_payment", str(attempt.identifier), "--verify", stdout=StringIO())
    else:
        reply.read.return_value = json.dumps({"data": {"code": 100, "ref_id": 456}}).encode()
        assert anonymous.get(callback, {"Authority": AUTHORITY, "Status": "OK"}).status_code == 200
    assert anonymous.get(callback, {"Authority": AUTHORITY, "Status": "OK"}).status_code == 200
    assert wire.request.call_count == (3 if language == "en" else 2)
    payload = json.loads(wire.request.call_args.kwargs["body"])
    assert payload["amount"] == 6100 and payload["authority"] == AUTHORITY
    attempt.refresh_from_db()
    order.refresh_from_db()
    variant.refresh_from_db()
    simple_variant.refresh_from_db()
    assert attempt.state == "verified" and attempt.reference == "456" and order.payment == "paid"
    assert variant.stock == simple_variant.stock == 2
    assert order.items.filter(reservation__state="consumed").count() == 2
    sales = CommercialChange.objects.filter(order_id=order.pk, kind="sale")
    assert sorted(sales.values_list("variant_id", "delta")) == sorted(
        [(variant.pk, -2), (simple_variant.pk, -2)]
    )
    assert OperationalEvent.objects.filter(order=order, kind="simulated").exists()
    assert report()["sales"]["total"] == order.total
    with override(language):
        assert (
            gettext("Payment was confirmed and the order was placed successfully.")
            in client.get(reverse("orders:detail", args=[order.pk])).content.decode()
        )
    assert order in client.get(reverse("orders:history")).context["page"].object_list
    # Review eligibility starts before delivery.
    with connection.cursor() as cursor:
        cursor.execute("SET green_jewelry.allow_test_review_payments = 'off'")
    try:
        assert (
            client.post(
                reverse("reviews:form", args=[product.pk]),
                {"rating": 5, "title": "آزمایش", "body": "متن"},
            ).status_code
            == 302
        )
        review = Review.objects.get()
        staff = User.objects.create_superuser("09123456780", password="fixture-password")
        admin = Client(HTTP_X_FORWARDED_PROTO="https")
        assert (
            admin.post(
                reverse("admin:login"), {"username": staff.mobile, "password": "fixture-password"}
            ).status_code
            == 302
        )
        listing = reverse("admin:orders_order_changelist")
        for action in ("confirm_paid", "process_paid"):
            assert (
                admin.post(listing, {"action": action, "_selected_action": order.pk}).status_code
                == 302
            )
        change_url = reverse("admin:orders_order_change", args=[order.pk])
        change = admin.get(change_url)
        data = {"notes": "", "tracking": "SYNTHETIC-TRACKING", "_save": "1"}
        for inline in change.context["inline_admin_formsets"]:
            formset = inline.formset
            data.update(
                {
                    f"{formset.prefix}-{key}": value
                    for key, value in formset.management_form.initial.items()
                }
            )
            for form in formset.initial_forms:
                data[f"{form.prefix}-id"] = form.instance.pk
        assert admin.post(change_url, data).status_code == 302
        for action in ("ship_paid", "deliver_paid"):
            assert (
                admin.post(listing, {"action": action, "_selected_action": order.pk}).status_code
                == 302
            )
        order.refresh_from_db()
        assert order.fulfillment == "delivered" and order.tracking == "SYNTHETIC-TRACKING"
        assert (
            "SYNTHETIC-TRACKING"
            in client.get(reverse("orders:detail", args=[order.pk])).content.decode()
        )
        assert (
            admin.post(
                reverse("admin:review_moderate", args=[review.pk]),
                {"action": "approve", "revision": review.revisions.first().pk},
            ).status_code
            == 302
        )
        review.refresh_from_db()
        assert review.published_id and review.evidence.order_id == order.pk
    finally:
        with connection.cursor() as cursor:
            cursor.execute("SET green_jewelry.allow_test_review_payments = 'on'")


@pytest.mark.django_db(transaction=True)
def test_reconciliation_races_callback(purchase, live_mock):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event

    from django.db import close_old_connections

    from apps.payments.services import initiate

    user, order, variant = purchase
    attempt = initiate(order.pk, user)
    entered, finish = Event(), Event()
    live_mock.reset_mock()

    def reply(url, payload, **kwargs):
        assert not connection.in_atomic_block
        entered.set()
        assert finish.wait(5)
        return {"data": {"code": 100, "ref_id": 456}}

    live_mock.side_effect = reply

    def callback():
        close_old_connections()
        try:
            return (
                Client()
                .get(reverse("payments:callback"), {"Authority": AUTHORITY, "Status": "OK"})
                .status_code
            )
        finally:
            connection.close()

    def reconcile():
        close_old_connections()
        try:
            out = StringIO()
            call_command("reconcile_payment", str(attempt.identifier), "--verify", stdout=out)
            return out.getvalue()
        finally:
            connection.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        a = pool.submit(callback)
        assert entered.wait(5)
        b = pool.submit(reconcile)
        finish.set()
        assert a.result(timeout=10) == 200 and "verified" in b.result(timeout=10)
    assert live_mock.call_count == 1
    order.refresh_from_db()
    variant.refresh_from_db()
    attempt.refresh_from_db()
    assert order.payment == "paid" and variant.stock == 0 and attempt.reference == "456"
    assert order.history.count() == 2 and order.items.get().reservation.state == "consumed"


@pytest.mark.django_db
def test_provider_acceptance_persistence_conflict_preserves_obligation(purchase, live_mock):
    from apps.payments.services import initiate

    user, order, variant = purchase
    PaymentAttempt.objects.create(
        order=order,
        amount=order.total,
        provider="zarinpal",
        environment="production",
        state="failed",
        authority=AUTHORITY,
    )
    attempt = initiate(order.pk, user)
    assert attempt.state == "unknown" and attempt.authority is None
    assert attempt.failure == "request_persistence_unresolved"
    assert initiate(order.pk, user).pk == attempt.pk and live_mock.call_count == 1
    order.refresh_from_db()
    variant.refresh_from_db()
    assert order.payment == "pending" and variant.stock == 1
    assert order.items.get().reservation.state == "active"
