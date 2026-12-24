from concurrent.futures import ThreadPoolExecutor

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, close_old_connections, connection, transaction
from django.urls import reverse

from apps.accounts.models import User
from apps.catalog.models import Product
from apps.payments.models import MockReceipt
from apps.payments.services import initiate, verify
from apps.reviews.forms import ReviewForm
from apps.reviews.models import Review, ReviewRevision
from apps.reviews.services import evidence_for, moderate, overview, submit, with_ratings, withdraw
from tests.test_payments import merchandise as merchandise
from tests.test_payments import purchase as purchase

pytestmark = pytest.mark.django_db


@pytest.fixture
def delivered(purchase):
    user, order, variant = purchase
    attempt = initiate(order.pk, user)
    MockReceipt.objects.create(attempt=attempt, outcome="success")
    assert verify(attempt).state == "verified"
    order.fulfillment = "delivered"
    order.save(update_fields=["fulfillment"])
    actor = User.objects.create_superuser("09123456788", password="test-password")
    return user, order, variant.product, actor


def test_lifecycle(delivered, client):
    user, order, product, actor = delivered
    review = submit(user, product, 5, body="<script>alert(1)</script>")
    assert overview(product)["count"] == 0
    moderate(actor, review.pk, "approve", review.revisions.first().pk)
    assert overview(product)["average"] == 5
    response = client.get(reverse("catalog:detail", args=[product.slug]))
    assert b"&lt;script&gt;" in response.content
    moderate(actor, review.pk, "reply", reply="پاسخ آزمایشی")
    submit(user, product, 2, edit=True)
    assert overview(product)["average"] == 5
    moderate(actor, review.pk, "reject", review.revisions.first().pk, reason="دلیل")
    assert overview(product)["average"] == 5
    submit(user, product, 3, edit=True)
    moderate(actor, review.pk, "approve", review.revisions.first().pk)
    assert overview(product)["average"] == 3
    withdraw(user, review.pk)
    assert overview(product)["count"] == 0
    assert submit(user, product, 4).pk == review.pk
    assert review.history.count() == 9


def test_eligibility(purchase):
    user, order, variant = purchase
    assert not evidence_for(user, variant.product)
    with pytest.raises(PermissionDenied):
        submit(user, variant.product, 5)


@pytest.mark.parametrize("rating", [0, 6, -1, 1, 2, 3, 4, 5])
def test_form_rating(rating):
    assert ReviewForm({"rating": rating}).is_valid() == (1 <= rating <= 5)


def test_constraints_and_ownership(delivered, client):
    user, order, product, actor = delivered
    review = submit(user, product, 4)
    with pytest.raises(ValidationError):
        submit(user, product, 5)
    with pytest.raises(IntegrityError), transaction.atomic():
        ReviewRevision.objects.filter(review=review).update(rating=0)
    with pytest.raises(IntegrityError), transaction.atomic():
        ReviewRevision.objects.filter(review=review).update(body="改")
    with pytest.raises(IntegrityError), transaction.atomic():
        review.delete()
    with pytest.raises(PermissionDenied):
        moderate(user, review.pk, "approve", review.revisions.first().pk)
    assert client.get(reverse("reviews:history")).status_code == 200
    assert client.get(reverse("reviews:withdraw", args=[review.pk])).status_code == 200
    assert Review.objects.get(pk=review.pk).withdrawn_at is None


def test_aggregate_queries(delivered, django_assert_num_queries):
    user, order, product, actor = delivered
    review = submit(user, product, 4)
    moderate(actor, review.pk, "approve", review.revisions.first().pk)
    with django_assert_num_queries(1):
        assert with_ratings(Product.objects.all()).get(pk=product.pk).rating_count == 1


@pytest.mark.django_db(transaction=True)
def test_concurrent_duplicate(delivered):
    user, order, product, actor = delivered
    assert connection.vendor == "postgresql"

    def attempt(_):
        close_old_connections()
        try:
            submit(user, product, 5)
            return True
        except ValidationError:
            return False
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(attempt, range(2))) == [False, True]
    assert Review.objects.count() == 1


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("operation", ["edit", "withdraw"])
def test_concurrent_moderation(delivered, operation):
    user, order, product, actor = delivered
    review = submit(user, product, 5)
    revision_id = review.revisions.first().pk

    def approve():
        close_old_connections()
        try:
            moderate(actor, review.pk, "approve", revision_id)
        except ValidationError:
            pass
        finally:
            close_old_connections()

    def change():
        close_old_connections()
        try:
            if operation == "edit":
                submit(user, product, 2, edit=True)
            else:
                withdraw(user, review.pk)
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(approve), pool.submit(change)]
        for future in futures:
            future.result()
    review.refresh_from_db()
    if operation == "withdraw":
        assert review.withdrawn_at and not review.published_id
        assert overview(product)["count"] == 0
    else:
        assert review.revisions.first().rating == 2
        assert review.revisions.first().state == "pending"
        assert overview(product)["count"] in (0, 1)


def test_refund_and_private_ownership(delivered, client):
    user, order, product, actor = delivered
    review = submit(user, product, 4)
    moderate(actor, review.pk, "approve", review.revisions.first().pk)
    order.payment = "refunded"
    order.save(update_fields=["payment"])
    assert overview(product)["count"] == 0
    assert not evidence_for(user, product)
    assert client.get(reverse("reviews:form", args=[product.pk])).status_code == 403
    with pytest.raises(Review.DoesNotExist):
        withdraw(actor, review.pk)


def purchase_fixture(
    user,
    variant,
    *,
    state="verified",
    payment="paid",
    fulfillment="delivered",
    reservation="consumed",
    amount=100,
    currency="IRT",
    provider="mock",
    environment="test",
    values=None,
    order=None,
):
    """Isolated test-only historical fixture, including intentionally invalid states."""
    from django.utils import timezone

    from apps.orders.models import InventoryReservation, Order, OrderItem, OrderStatusHistory
    from apps.payments.models import PaymentAttempt

    if order is None:
        order = Order.objects.create(
            customer=user,
            quote_digest="a" * 64,
            customer_snapshot={"first_name": "نام", "last_name": "خانوادگی"},
            address_snapshot={},
            shipping_snapshot={},
            subtotal=100,
            discount=0,
            shipping_fee=0,
            total=100,
            payment=payment,
            fulfillment=fulfillment,
            expires_at=timezone.now(),
        )
        PaymentAttempt.objects.create(
            order=order,
            state=state,
            amount=amount,
            currency=currency,
            provider=provider,
            environment=environment,
            verified_at=timezone.now() if state == "verified" else None,
        )
        if fulfillment == "delivered":
            OrderStatusHistory.objects.create(
                order=order, previous="shipped", current="delivered", reason="آزمایش"
            )
    item = OrderItem.objects.create(
        order=order,
        variant=variant,
        snapshot={
            "product": variant.product_id,
            "variant": variant.pk,
            "sku": variant.sku,
            "title": variant.product.title,
            "values": values or [],
        },
        quantity=1,
        original=100,
        effective=100,
        subtotal=100,
    )
    InventoryReservation.objects.create(
        item=item, variant=variant, quantity=1, expires_at=timezone.now(), state=reservation
    )
    return item


@pytest.mark.parametrize(
    "kwargs",
    [
        {"state": "failed"},
        {"state": "cancelled"},
        {"state": "unknown"},
        {"state": "reconcile"},
        {"reservation": "active"},
        {"amount": 101},
        {"currency": "IRR"},
        {"fulfillment": "cancelled"},
        {"fulfillment": "expired"},
        {"payment": "refunded"},
    ],
)
def test_invalid_purchase_matrix(merchandise, kwargs):
    variant, _ = merchandise
    user = User.objects.create_user("09123456789")
    purchase_fixture(user, variant, **kwargs)
    assert evidence_for(user, variant.product) is None
    with pytest.raises(PermissionDenied):
        submit(user, variant.product, 5)


def test_alternative_purchase_and_fresh_moderation(delivered):
    user, order, product, actor = delivered
    variant = order.items.get().variant
    review = submit(user, product, 4)
    original = review.evidence_id
    moderate(actor, review.pk, "approve", review.revisions.first().pk)
    alternative = purchase_fixture(user, variant, fulfillment="pending")
    order.payment = "refunded"
    order.save(update_fields=["payment"])
    assert overview(product)["count"] == 1
    assert review.history.filter(action="evidence", evidence=alternative).exists()
    alternative.order.payment = "refunded"
    alternative.order.save(update_fields=["payment"])
    assert overview(product)["count"] == 0
    review.refresh_from_db()
    assert review.published_id is None
    assert review.history.filter(action="invalidate").exists()
    new = purchase_fixture(user, variant, fulfillment="pending")
    assert overview(product)["count"] == 0
    assert submit(user, product, 5, edit=True).pk == review.pk
    moderate(actor, review.pk, "approve", review.revisions.first().pk)
    assert overview(product)["average"] == 5
    review.refresh_from_db()
    assert review.evidence_id == original
    assert review.history.filter(action="approve", evidence=new).exists()


def test_ownership_csrf_and_protected_pointer(delivered, client):
    from django.contrib.auth.models import AnonymousUser
    from django.test import Client

    from apps.accounts.session import CUSTOMER_BACKEND, SESSION_CONTEXT
    from tests.test_storefront import make_product

    user, order, product, actor = delivered
    review = submit(user, product, 4)
    other, variant = make_product(product.primary_category, "unrelated")
    with pytest.raises(PermissionDenied):
        submit(AnonymousUser(), product, 4)
    with pytest.raises(PermissionDenied):
        submit(actor, product, 4, edit=True)
    with pytest.raises(PermissionDenied):
        submit(user, other, 4)
    with pytest.raises(PermissionDenied):
        moderate(user, review.pk, "reply", reply="private")
    purchase_fixture(user, variant)
    other_review = submit(user, other, 3)
    moderate(actor, other_review.pk, "approve", other_review.revisions.first().pk)
    with pytest.raises(IntegrityError), transaction.atomic():
        Review.objects.filter(pk=review.pk).update(published_id=other_review.revisions.first().pk)
    with pytest.raises(IntegrityError), transaction.atomic():
        Review.objects.filter(pk=review.pk).update(evidence_id=other_review.evidence_id)
    assert client.get(reverse("reviews:form", args=[product.pk])).status_code == 200
    assert review.revisions.count() == 1
    secure = Client(enforce_csrf_checks=True)
    secure.force_login(user, backend=CUSTOMER_BACKEND)
    session = secure.session
    session[SESSION_CONTEXT] = "customer"
    session.save()
    assert secure.post(reverse("reviews:form", args=[product.pk]), {"rating": 5}).status_code == 403
    assert secure.post(reverse("reviews:withdraw", args=[review.pk])).status_code == 403
    assert client.put(reverse("reviews:withdraw", args=[review.pk])).status_code == 405
    outsider = User.objects.create_user("09123456777", mobile_verified_at=user.mobile_verified_at)
    client.force_login(outsider, backend=CUSTOMER_BACKEND)
    session = client.session
    session[SESSION_CONTEXT] = "customer"
    session.save()
    assert client.get(reverse("reviews:withdraw", args=[review.pk])).status_code == 404
    assert (
        client.post(
            reverse("reviews:form", args=[product.pk]), {"rating": 5, "intent": "edit"}
        ).status_code
        == 403
    )


@pytest.mark.parametrize("operation", ["submit", "approve", "withdraw"])
def test_review_rollback(delivered, monkeypatch, operation):
    from apps.reviews import services

    user, order, product, actor = delivered
    review = None if operation == "submit" else submit(user, product, 4)
    if operation == "withdraw":
        moderate(actor, review.pk, "approve", review.revisions.first().pk)
    before = overview(product)
    count = review.history.count() if review else 0

    def failure(*args, **kwargs):
        raise RuntimeError("rollback")

    monkeypatch.setattr(services, "log", failure)
    with pytest.raises(RuntimeError):
        if operation == "submit":
            submit(user, product, 4)
        elif operation == "approve":
            moderate(actor, review.pk, "approve", review.revisions.first().pk)
        else:
            withdraw(user, review.pk)
    assert overview(product) == before
    if review:
        review.refresh_from_db()
        assert review.history.count() == count
        assert review.withdrawn_at is None
    else:
        assert not Review.objects.exists()


def test_historical_variation_and_delivery(merchandise, client):
    from apps.orders.dates import jalali_datetime
    from tests.test_shopping import customer

    variant, _ = merchandise
    user = customer(client)
    item = purchase_fixture(user, variant, values=[["رنگ", "طلایی تاریخی"]])
    delivery = item.order.history.get(current="delivered").created_at
    response = client.get(reverse("reviews:history"))
    assert "طلایی تاریخی" in response.content.decode()
    assert jalali_datetime(delivery) in response.content.decode()
    review = submit(user, variant.product, 5)
    actor = User.objects.create_superuser("09123456788", password="test-password")
    moderate(actor, review.pk, "approve", review.revisions.first().pk)
    response = client.get(reverse("catalog:detail", args=[variant.product.slug]))
    assert "طلایی تاریخی" in response.content.decode()
    variant.product.status = "archived"
    variant.product.save(update_fields=["status"])
    with pytest.raises(PermissionDenied):
        submit(user, variant.product, 3, edit=True)
    withdraw(user, review.pk)
    assert overview(variant.product)["count"] == 0


def test_query_scaling(delivered, client):
    from django.contrib import admin
    from django.test import RequestFactory
    from django.test.utils import CaptureQueriesContext
    from django.utils import timezone

    from apps.catalog.views import card, prepared
    from apps.reviews.views import public_context
    from tests.test_storefront import make_product

    user, order, product, actor = delivered
    factory = RequestFactory()
    request = factory.get("/")
    request.user = user
    staff_request = factory.get("/admin/reviews/review/")
    staff_request.user = actor
    review_admin = admin.site._registry[Review]
    measures = {}
    previous = 0
    for size in (1, 5, 10, 20):
        for i in range(previous, size):
            p, v = make_product(product.primary_category, f"rated-{i}")
            purchase_fixture(user, v)
            r = submit(user, p, 4)
            moderate(actor, r.pk, "approve", r.revisions.first().pk)
            _, waiting = make_product(product.primary_category, f"waiting-{i}")
            purchase_fixture(user, waiting)
            buyer = User.objects.create_user(f"0900000{i:04d}")
            purchase_fixture(buyer, order.items.get().variant)
            r = submit(buyer, product, 5)
            moderate(actor, r.pk, "approve", r.revisions.first().pk)
        previous = size
        counts = []
        for operation in (
            lambda: [
                card(p, timezone.now())
                for p in prepared(Product.objects.filter(slug__startswith="rated-"))
            ],
            lambda: list(public_context(request, product)["review_page"]),
            lambda: client.get(reverse("reviews:history")),
            lambda: [
                review_admin.status(r)
                for r in review_admin.get_queryset(staff_request).select_related(
                    "product", "customer", "published"
                )
            ],
        ):
            with CaptureQueriesContext(connection) as captured:
                result = operation()
            if hasattr(result, "status_code"):
                assert result.status_code == 200
            counts.append(len(captured))
        measures[size] = counts
    print("REVIEW_QUERY_COUNTS", measures)
    assert max(measures[20][i] - measures[1][i] for i in range(4)) <= 2


def test_multiple_purchased_variations_deduplicate(merchandise, client):
    from apps.catalog.models import Attribute, AttributeValue, ProductImage, Variant
    from apps.catalog.services import save_variant, set_status
    from tests.test_shopping import customer

    base, _ = merchandise
    user = customer(client)
    product = Product.objects.create(
        primary_category=base.product.primary_category,
        slug="review-variable",
        title="مدل آزمایشی",
        kind=Product.Kind.VARIABLE,
    )
    attr = Attribute.objects.create(name="رنگ")
    product.variation_attributes.add(attr)
    variants = []
    for name in ("طلایی", "نقره‌ای"):
        value = AttributeValue.objects.create(attribute=attr, name=name)
        variants.append(save_variant(Variant(product=product, price=100, stock=5), [value]))
    ProductImage.objects.create(product=product, file="catalog/test.webp", cover=True)
    set_status(product.pk, Product.Status.PUBLISHED)
    first = purchase_fixture(user, variants[0], values=[["رنگ", "طلایی"]])
    purchase_fixture(user, variants[1], values=[["رنگ", "نقره‌ای"]], order=first.order)
    purchase_fixture(user, variants[0], values=[["رنگ", "طلایی"]])
    assert client.get(reverse("reviews:history")).context["waiting"].paginator.count == 1
    review = submit(user, product, 5)
    with pytest.raises(ValidationError):
        submit(user, product, 4)
    assert Review.objects.filter(customer=user, product=product).count() == 1
    assert review.evidence.snapshot["values"] == [["رنگ", "طلایی"]]


def test_mock_immediate_review_and_production_isolation(purchase, settings, client):
    from apps.orders.dates import jalali_datetime

    user, order, variant = purchase
    attempt = initiate(order.pk, user)
    MockReceipt.objects.create(attempt=attempt, outcome="success")
    assert verify(attempt).state == "verified"
    order.refresh_from_db()
    assert order.fulfillment == "pending"
    assert evidence_for(user, variant.product)
    actor = User.objects.create_superuser("09123456788", password="test-password")
    history = client.get(reverse("reviews:history"))
    assert history.context["waiting"].paginator.count == 1
    assert (
        jalali_datetime(attempt.__class__.objects.get(pk=attempt.pk).verified_at)
        in history.content.decode()
    )
    assert "تحویل سفارش:" not in history.content.decode()
    detail = client.get(reverse("orders:detail", args=[order.pk]))
    assert reverse("reviews:form", args=[variant.product_id]) in detail.content.decode()
    response = client.post(reverse("reviews:form", args=[variant.product_id]), {"rating": 5})
    assert response.status_code == 302
    review = Review.objects.get(customer=user, product=variant.product)
    moderate(actor, review.pk, "approve", review.revisions.first().pk)
    assert overview(variant.product)["count"] == 1
    settings.PAYMENT_ALLOW_MOCK = False
    assert not evidence_for(user, variant.product)
    assert overview(variant.product)["count"] == 0
    with pytest.raises(PermissionDenied):
        submit(user, variant.product, 4, edit=True)


def test_trigger_excludes_mock_when_connection_is_production(delivered):
    user, order, product, actor = delivered
    review = submit(user, product, 4)
    moderate(actor, review.pk, "approve", review.revisions.first().pk)
    purchase_fixture(user, order.items.get().variant)
    with connection.cursor() as cursor:
        cursor.execute("SET LOCAL green_jewelry.allow_test_review_payments = 'off'")
    order.payment = "refunded"
    order.save(update_fields=["payment"])
    review.refresh_from_db()
    assert review.published_id is None
    assert review.history.filter(action="invalidate").exists()


@pytest.mark.parametrize(
    "fulfillment", ["pending", "confirmed", "processing", "shipped", "delivered"]
)
@pytest.mark.parametrize("provider,environment", [("mock", "test"), ("zarinpal", "sandbox")])
def test_verified_payment_eligible_statuses(merchandise, fulfillment, provider, environment):
    variant, _ = merchandise
    user = User.objects.create_user("09123456789")
    item = purchase_fixture(
        user, variant, fulfillment=fulfillment, provider=provider, environment=environment
    )
    review = submit(user, variant.product, 5)
    assert review.evidence_id == item.pk
    actor = User.objects.create_superuser("09123456788", password="test-password")
    moderate(actor, review.pk, "approve", review.revisions.first().pk)
    assert overview(variant.product)["count"] == 1
    # Trigger retains valid publication through ordinary fulfillment transitions.
    item.order.fulfillment = "confirmed"
    item.order.save(update_fields=["fulfillment"])
    review.refresh_from_db()
    assert review.published_id and overview(variant.product)["count"] == 1
    item.order.fulfillment = "cancelled"
    item.order.save(update_fields=["fulfillment"])
    review.refresh_from_db()
    assert review.published_id is None and overview(variant.product)["count"] == 0


def test_completed_purchase_and_review_survive_catalog_deletion(merchandise):
    from apps.catalog.services import delete_catalog_product
    from apps.wishlist.models import WishlistItem

    variant, _ = merchandise
    product = variant.product
    customer = User.objects.create_user("09123456789")
    actor = User.objects.create_superuser("09123456780", password="fixture-password")
    item = purchase_fixture(customer, variant)
    review = submit(customer, product, 4)
    moderate(actor, review.pk, "approve", review.revisions.first().pk)
    WishlistItem.objects.create(customer=customer, product=product)

    snapshot = item.snapshot.copy()
    order = item.order
    payment = order.payments.get()
    variant_id, product_id = variant.pk, product.pk
    delete_catalog_product(product_id, detach_history=True)

    item.refresh_from_db()
    review.refresh_from_db()
    assert item.variant_id is None and item.historical_variant_id == variant_id
    assert item.snapshot == snapshot and item.product_label == product.title
    assert item.reservation.variant_id is None
    assert item.reservation.historical_variant_id == variant_id
    assert item.reservation.state == "consumed"
    assert order.payments.get().pk == payment.pk and order.history.exists()
    assert review.product_id is None and review.historical_product_id == product_id
    assert review.published.rating == 4 and review.history.count() == 2
    assert review.product_title == product.title
    assert not WishlistItem.objects.filter(pk__isnull=False).exists()


@pytest.mark.parametrize(
    ("attempt", "reservation"),
    [("reconcile", "consumed"), ("verified", "active")],
)
def test_operational_obligations_block_catalog_deletion(merchandise, attempt, reservation):
    from apps.catalog.services import delete_catalog_product

    variant, _ = merchandise
    customer = User.objects.create_user("09123456789")
    item = purchase_fixture(customer, variant, state=attempt, reservation=reservation)
    with pytest.raises(ValidationError, match="رزرو فعال"):
        delete_catalog_product(variant.product_id, detach_history=True)
    with pytest.raises(IntegrityError), transaction.atomic():
        type(item).objects.filter(pk=item.pk).update(variant=None)
    item.refresh_from_db()
    assert item.variant_id == variant.pk
    assert item.reservation.variant_id == variant.pk
    assert item.order.payments.get().state == attempt


def test_moderation_history_and_reply_admin_labels(delivered, client):
    from apps.reviews.models import ReviewModerationHistory, ReviewReply

    user, _, product, actor = delivered
    review = submit(user, product, 4, body="متن خصوصی نظر")
    moderate(actor, review.pk, "approve", review.revisions.first().pk)
    moderate(actor, review.pk, "reply", reply="متن خصوصی پاسخ")
    history = review.history.get(action="approve")
    reply = ReviewReply.objects.get(revision__review=review)
    digits = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
    review_number = str(review.pk).translate(digits)
    history_number = str(history.pk).translate(digits)
    reply_number = str(reply.pk).translate(digits)
    assert str(history) == (
        f"سابقه بررسی شماره {history_number} — نظر شماره {review_number}"
        f" — تأیید نظر — {product.title}"
    )
    assert str(reply) == (
        f"پاسخ مدیریت شماره {reply_number} — نظر شماره {review_number} — {product.title}"
    )

    assert (
        client.post(
            reverse("admin:login"), {"username": actor.mobile, "password": "test-password"}
        ).status_code
        == 302
    )
    for name, record in (
        ("admin:reviews_reviewmoderationhistory_changelist", history),
        ("admin:reviews_reviewreply_changelist", reply),
    ):
        response = client.get(reverse(name))
        assert response.status_code == 200
        assert str(record) in response.content.decode()
        assert "متن خصوصی" not in response.content.decode()
        assert not response.context["has_add_permission"]

    # Exercise historical title fallback without changing any persisted relationship.
    review.product = None
    history.review = review
    reply.revision.review = review
    assert str(history).endswith(review.evidence.product_label)
    assert str(reply).endswith(review.evidence.product_label)
    assert "عملیات نامشخص" in str(ReviewModerationHistory(action="unknown"))
    assert "محصول نامشخص" in str(ReviewReply())


@pytest.mark.django_db(transaction=True)
def test_i18n_metadata_upgrade_preserves_historical_records(delivered, settings, tmp_path):
    from django.apps import apps
    from django.db.migrations.executor import MigrationExecutor

    from scripts.verification.fingerprint import migration_fingerprint

    settings.MEDIA_ROOT = tmp_path
    media = tmp_path / "retained-image.webp"
    media.write_bytes(b"preservation fixture")
    user, order, product, actor = delivered
    assert order.reference.startswith("AWIM-ORD-")
    review = submit(user, product, 4, body="نظر آزمایشی")
    moderate(actor, review.pk, "approve", review.revisions.first().pk)
    moderate(actor, review.pk, "reply", reply="پاسخ آزمایشی")
    assert connection.vendor == "postgresql"
    models = [
        apps.get_model(label)
        for label in (
            "catalog.Product",
            "orders.Order",
            "orders.OrderItem",
            "orders.InventoryReservation",
            "payments.PaymentAttempt",
            "reviews.Review",
            "reviews.ReviewRevision",
            "reviews.ReviewModerationHistory",
            "reviews.ReviewReply",
        )
    ]

    english_fields = {
        "alt_en",
        "name_en",
        "title_en",
        "summary_en",
        "description_en",
        "seo_title_en",
        "seo_description_en",
        "merchant_fingerprint",  # Added in Phase 5.3, absent at historical baseline.
        "reference_prefix",  # Introduced after the historical schema below.
    }

    def historical_fingerprint():
        return migration_fingerprint(
            exclude_fields=english_fields,
            exclude_models={
                "catalog.DepartmentPresentation",
                "catalog.CommercialChange",
                "orders.OperationalEvent",
            },
        )

    def snapshot():
        return [
            list(
                model.objects.order_by("pk").values(
                    *(
                        field.attname
                        for field in model._meta.concrete_fields
                        if field.name not in english_fields
                    )
                )
            )
            for model in models
        ]

    before = snapshot()
    before_fingerprint = historical_fingerprint()
    assert before_fingerprint == historical_fingerprint()
    assert before_fingerprint["groups"]["reviews.ReviewReply"]["count"] == 1
    assert before_fingerprint["media"]["files"] == 1
    baseline = [
        ("accounts", "0005_otpchallenge_consumed_at"),
        ("catalog", "0006_department_story_categories"),
        ("orders", "0003_inventoryreservation_historical_variant_id_and_more"),
        ("payments", "0002_financial_guard"),
        ("reviews", "0007_review_historical_product_id_alter_review_product"),
        ("shipping", "0003_cityrate_provincerate"),
    ]
    try:
        MigrationExecutor(connection).migrate(baseline)
        assert snapshot() == before
        assert historical_fingerprint() == before_fingerprint
    finally:
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())
    assert snapshot() == before
    assert historical_fingerprint() == before_fingerprint
    order.refresh_from_db()
    assert order.reference == f"GJ-ORD-{order.pk:06d}"
    product.refresh_from_db()
    assert product.title_en == product.summary_en == product.description_en == ""
    assert product.primary_category.name_en == ""
    media.write_bytes(b"changed fixture")
    assert historical_fingerprint()["media"]["sha256"] != before_fingerprint["media"]["sha256"]


@pytest.mark.django_db(transaction=True)
def test_phase52_financial_schema_upgrade_preserves_evidence(delivered, settings, tmp_path):
    from django.db.migrations.executor import MigrationExecutor

    from apps.payments.models import PaymentAttempt
    from scripts.verification.fingerprint import migration_fingerprint

    user, order, product, actor = delivered
    review = submit(user, product, 4)
    moderate(actor, review.pk, "approve", review.revisions.first().pk)
    variant = order.items.get().variant
    # Representative historical sandbox and unresolved attempts, with no merchant binding.
    sandbox = purchase_fixture(user, variant, provider="zarinpal", environment="sandbox")
    unresolved = purchase_fixture(
        user,
        variant,
        provider="zarinpal",
        environment="sandbox",
        state="unknown",
        payment="pending",
        fulfillment="pending",
        reservation="active",
    )
    settings.MEDIA_ROOT = tmp_path
    (tmp_path / "fixture.webp").write_bytes(b"historical fixture")
    old_targets = [
        ("payments", "0003_alter_paymentattempt_options_and_more"),
        ("reviews", "0008_alter_review_options_and_more"),
    ]
    executor = MigrationExecutor(connection)
    latest = executor.loader.graph.leaf_nodes()
    projection = {"merchant_fingerprint"}
    before = migration_fingerprint(exclude_fields=projection)
    try:
        executor.migrate(old_targets)
        assert migration_fingerprint(exclude_fields=projection) == before
    finally:
        MigrationExecutor(connection).migrate(latest)
    assert migration_fingerprint(exclude_fields=projection) == before
    assert PaymentAttempt.objects.count() == 3
    assert not PaymentAttempt.objects.exclude(merchant_fingerprint="").exists()
    assert evidence_for(user, product) is not None
    review.refresh_from_db()
    assert review.published_id
    assert verify(sandbox.order.payments.get()).state == "verified"
    with pytest.raises(IntegrityError), transaction.atomic():
        PaymentAttempt.objects.filter(order=unresolved.order).update(merchant_fingerprint="a" * 64)
    # The DB guard rejects updates to the binding even on unresolved attempts.
    settings.PAYMENT_ALLOW_MOCK = False
    assert evidence_for(user, product) is None
    assert not overview(product)["count"]
