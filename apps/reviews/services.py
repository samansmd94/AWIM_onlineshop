from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Avg, BigIntegerField, Count, Exists, F, OuterRef, Q
from django.db.models.fields.json import KeyTextTransform
from django.db.models.functions import Cast
from django.utils import timezone

from apps.catalog.models import Product
from apps.orders.models import OrderItem, OrderStatusHistory
from apps.payments.models import PaymentAttempt

from .models import Review, ReviewModerationHistory, ReviewReply, ReviewRevision

ELIGIBLE_FULFILLMENT = ("pending", "confirmed", "processing", "shipped", "delivered")


def verified_payments():
    # Only simulated providers exist today; never treat these as commercial evidence.
    verified = PaymentAttempt.objects.filter(
        order_id=OuterRef("order_id"),
        state="verified",
        amount=OuterRef("order__total"),
        currency="IRT",
        verified_at__isnull=False,
    ).filter(Q(provider="mock", environment="test") | Q(provider="zarinpal", environment="sandbox"))
    if not settings.PAYMENT_ALLOW_MOCK:
        verified = verified.none()
    return verified


def qualifying_items():
    verified = verified_payments()
    bad = OrderItem.objects.filter(order_id=OuterRef("order_id")).exclude(
        reservation__state="consumed"
    )
    return (
        OrderItem.objects.filter(
            order__payment="paid",
            order__fulfillment__in=ELIGIBLE_FULFILLMENT,
            reservation__state="consumed",
        )
        .alias(historical_product=Cast(KeyTextTransform("product", "snapshot"), BigIntegerField()))
        .filter(Exists(verified), ~Exists(bad), historical_product=F("variant__product_id"))
    )


def eligible_items(customer):
    if not customer.is_authenticated:
        return OrderItem.objects.none()
    return qualifying_items().filter(order__customer_id=customer.pk)


def historical_variation(snapshot):
    return "، ".join(
        f"{pair[0]}: {pair[1]}"
        for pair in (snapshot.get("values") or [])
        if isinstance(pair, (list, tuple))
        and len(pair) == 2
        and all(isinstance(value, str) and value.strip() for value in pair)
    )


def purchase_items(customer):
    from django.db.models import Subquery

    delivery = OrderStatusHistory.objects.filter(
        order_id=OuterRef("order_id"), current="delivered"
    ).order_by("-created_at", "-pk")
    return (
        eligible_items(customer)
        .annotate(
            delivery_date=Subquery(delivery.values("created_at")[:1]),
            purchase_date=Subquery(
                verified_payments().order_by("-verified_at", "-pk").values("verified_at")[:1]
            ),
        )
        .order_by(F("purchase_date").desc(nulls_last=True), "-order_id", "-pk")
    )


def evidence_for(customer, product):
    return purchase_items(customer).filter(snapshot__product=product.pk).first()


def public_reviews(product=None):
    qs = Review.objects.filter(published__state="approved", withdrawn_at__isnull=True)
    # An invalidated purchase is never publicly represented as verified.
    qs = qs.filter(
        Exists(
            qualifying_items().filter(
                order__customer_id=OuterRef("customer_id"),
                historical_product=OuterRef("product_id"),
            )
        )
    )
    return qs.filter(product=product) if product is not None else qs


def with_ratings(query):
    from django.db.models import FloatField, IntegerField, Subquery
    from django.db.models.functions import Coalesce

    stats = public_reviews().filter(product_id=OuterRef("pk")).order_by().values("product_id")
    return query.annotate(
        rating_count=Coalesce(
            Subquery(stats.annotate(n=Count("pk")).values("n"), output_field=IntegerField()), 0
        ),
        rating_average=Subquery(
            stats.annotate(a=Avg("published__rating")).values("a"), output_field=FloatField()
        ),
    )


def log(review, actor, action, revision=None, reason="", evidence=None):
    ReviewModerationHistory.objects.create(
        review=review,
        actor_id=actor.pk,
        action=action,
        revision=revision,
        reason=reason,
        evidence=evidence,
    )


@transaction.atomic
def submit(customer, product, rating, title="", body="", *, edit=False):
    if not customer.is_authenticated:
        raise PermissionDenied
    # Serializes creation even when no review row yet exists.
    product = Product.objects.select_for_update().get(pk=product.pk)
    evidence = evidence_for(customer, product)
    if not evidence or product.status != Product.Status.PUBLISHED:
        raise PermissionDenied
    if type(rating) is not int or not 1 <= rating <= 5:
        raise ValidationError("امتیاز باید بین یک تا پنج باشد.")
    title, body = title.strip(), body.strip()
    if len(title) > 120 or len(body) > 2000:
        raise ValidationError("متن نظر بیش از حد مجاز است.")
    review = (
        Review.objects.select_for_update().filter(customer_id=customer.pk, product=product).first()
    )
    if review is None:
        if edit:
            raise PermissionDenied
        review = Review.objects.create(customer_id=customer.pk, product=product, evidence=evidence)
    elif not edit and not review.withdrawn_at:
        raise ValidationError("برای این محصول قبلاً نظر ثبت کرده‌اید.")
    elif edit and review.withdrawn_at:
        raise PermissionDenied
    review.revisions.filter(state="pending").update(state="superseded")
    revision = ReviewRevision.objects.create(review=review, rating=rating, title=title, body=body)
    review.withdrawn_at = None
    review.save(update_fields=["withdrawn_at", "updated_at"])
    log(review, customer, "submit", revision, evidence=evidence)
    return review


def moderator_required(actor):
    if not actor.is_active or not actor.is_staff or not actor.has_perm("reviews.change_review"):
        raise PermissionDenied


@transaction.atomic
def moderate(actor, review_id, action, revision_id=None, reason="", reply=""):
    moderator_required(actor)
    review = Review.objects.select_for_update().get(pk=review_id)
    if review.withdrawn_at:
        raise ValidationError("نظر پس گرفته شده است.")
    revision = review.revisions.filter(pk=revision_id, state="pending").first()
    evidence = None
    if action == "restore":
        if review.published_id or not reason.strip():
            raise ValidationError("دلیل بازگردانی لازم است.")
        revision = review.revisions.filter(
            pk=revision_id, state="superseded", approved_at__isnull=False
        ).first()
        evidence = evidence_for(review.customer, review.product)
        if not revision or not evidence:
            raise ValidationError("نسخه قابل بازگردانی نیست.")
        revision.state = "approved"
        revision.approved_at = timezone.now()
        revision.save(update_fields=["state", "approved_at"])
        review.published = revision
    elif action in ("approve", "reject"):
        if not revision:
            raise ValidationError("نسخه در انتظار بررسی نیست.")
        if action == "approve":
            evidence = evidence_for(review.customer, review.product)
            if not evidence:
                raise ValidationError("خرید معتبر نیست.")
            if review.published_id:
                review.revisions.filter(pk=review.published_id).update(state="superseded")
            revision.state = "approved"
            revision.approved_at = timezone.now()
            review.published = revision
        else:
            if not reason.strip():
                raise ValidationError("دلیل رد را وارد کنید.")
            revision.state = "rejected"
        revision.save(update_fields=["state", "approved_at"])
    elif action == "hide":
        if not review.published_id or not reason.strip():
            raise ValidationError("نظر منتشر شده و دلیل لازم است.")
        revision = review.published
        revision.state = "superseded"
        revision.save(update_fields=["state"])
        review.published = None
    elif action in ("reply", "remove_reply"):
        if not review.published_id:
            raise ValidationError("نظر منتشر نشده است.")
        revision = review.published
        reply = reply.strip()
        if action == "reply" and (not reply or len(reply) > 2000):
            raise ValidationError("متن پاسخ معتبر نیست.")
        ReviewReply.objects.create(
            revision=revision, actor=actor, body=reply if action == "reply" else ""
        )
    else:
        raise ValidationError("عملیات نامعتبر است.")
    review.save(update_fields=["published", "updated_at"])
    log(review, actor, action, revision, reason, evidence=evidence)
    return review


@transaction.atomic
def withdraw(customer, review_id):
    if not customer.is_authenticated:
        raise PermissionDenied
    review = Review.objects.select_for_update().get(pk=review_id, customer_id=customer.pk)
    if review.withdrawn_at:
        return
    review.revisions.filter(Q(state="pending") | Q(pk=review.published_id)).update(
        state="superseded"
    )
    review.published = None
    review.withdrawn_at = timezone.now()
    review.save(update_fields=["published", "withdrawn_at", "updated_at"])
    log(review, customer, "withdraw")


def overview(product):
    qs = public_reviews(product)
    stats = qs.aggregate(average=Avg("published__rating"), count=Count("pk"))
    distribution = dict(
        qs.values("published__rating").annotate(n=Count("pk")).values_list("published__rating", "n")
    )
    stats["distribution"] = [
        (i, distribution.get(i, 0), round(100 * distribution.get(i, 0) / max(stats["count"], 1)))
        for i in range(5, 0, -1)
    ]
    return stats
