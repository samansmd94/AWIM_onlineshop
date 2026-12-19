from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _


class Review(models.Model):
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, verbose_name=_("Customer")
    )
    product = models.ForeignKey(
        "catalog.Product",
        null=True,
        on_delete=models.SET_NULL,
        related_name="reviews",
        verbose_name=_("Product"),
    )
    historical_product_id = models.PositiveBigIntegerField(null=True, editable=False)
    evidence = models.ForeignKey(
        "orders.OrderItem", on_delete=models.PROTECT, verbose_name=_("Purchase evidence")
    )
    published = models.ForeignKey(
        "ReviewRevision",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="+",
        verbose_name=_("Published revision"),
    )
    withdrawn_at = models.DateTimeField(_("Withdrawal time"), null=True, blank=True)
    created_at = models.DateTimeField(_("Creation date"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Last update"), auto_now=True)

    class Meta:
        verbose_name = _("Customer review")
        verbose_name_plural = _("Customer reviews")
        constraints = [
            models.UniqueConstraint(
                fields=["customer", "product"], name="review_customer_product_unique"
            ),
            models.CheckConstraint(
                condition=Q(withdrawn_at__isnull=True) | Q(published__isnull=True),
                name="withdrawn_review_not_public",
            ),
        ]

    @property
    def product_title(self):
        return self.product.title if self.product_id else self.evidence.product_label

    def __str__(self):
        return gettext("Review of %(product)s") % {"product": self.product_title}


class ReviewRevision(models.Model):
    class State(models.TextChoices):
        PENDING = "pending", _("Pending approval")
        APPROVED = "approved", _("Published")
        REJECTED = "rejected", _("Rejected")
        SUPERSEDED = "superseded", _("Previous revision")

    review = models.ForeignKey(
        Review, on_delete=models.PROTECT, related_name="revisions", verbose_name=_("Review")
    )
    rating = models.PositiveSmallIntegerField(_("Rating"))
    title = models.CharField(_("Title"), max_length=120, blank=True)
    body = models.TextField(_("Review text"), max_length=2000, blank=True)
    state = models.CharField(
        _("Status"), max_length=12, choices=State.choices, default=State.PENDING
    )
    created_at = models.DateTimeField(_("Creation time"), auto_now_add=True)
    approved_at = models.DateTimeField(_("Approval time"), null=True, blank=True)

    class Meta:
        verbose_name = _("Review revision")
        verbose_name_plural = _("Review revisions")
        ordering = ["-pk"]
        constraints = [
            models.CheckConstraint(condition=Q(rating__range=(1, 5)), name="review_rating_range"),
            models.UniqueConstraint(
                fields=["review"], condition=Q(state="pending"), name="review_one_pending"
            ),
            models.CheckConstraint(
                condition=~Q(state="approved") | Q(approved_at__isnull=False),
                name="review_approved_timestamp",
            ),
        ]

    def __str__(self):
        return gettext("Revision %(record)s — %(status)s") % {
            "record": self.pk,
            "status": self.get_state_display(),
        }


class ReviewModerationHistory(models.Model):
    review = models.ForeignKey(
        Review, on_delete=models.PROTECT, related_name="history", verbose_name=_("Review")
    )
    revision = models.ForeignKey(
        ReviewRevision, on_delete=models.PROTECT, null=True, verbose_name=_("Revision")
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, verbose_name=_("User")
    )
    evidence = models.ForeignKey(
        "orders.OrderItem",
        on_delete=models.PROTECT,
        null=True,
        verbose_name=_("Reviewed purchase evidence"),
    )
    action = models.CharField(_("Action"), max_length=20)
    reason = models.TextField(_("Internal reason"), blank=True)
    created_at = models.DateTimeField(_("Time"), auto_now_add=True)

    class Meta:
        verbose_name = _("Moderation history")
        verbose_name_plural = _("Moderation records")

    def __str__(self):
        digits = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
        action = {
            "submit": gettext("Submit review"),
            "approve": gettext("Approve review"),
            "reject": gettext("Reject review"),
            "restore": gettext("Restore review"),
            "hide": gettext("Hide review"),
            "reply": gettext("Submit management reply"),
            "remove_reply": gettext("Remove management reply"),
            "withdraw": gettext("Withdraw review"),
            "invalidate": gettext("Invalidate review"),
            "evidence": gettext("Record alternate valid purchase evidence"),
        }.get(self.action, gettext("Unknown action"))
        record = str(self.pk or gettext("Unsaved")).translate(digits)
        review_id = str(self.review_id or gettext("Unknown")).translate(digits)
        title = getattr(getattr(self, "review", None), "product_title", None) or gettext(
            "Unknown product"
        )
        return gettext(
            "Moderation record %(record)s — Review %(review)s — %(action)s — %(product)s"
        ) % {"record": record, "review": review_id, "action": action, "product": title}


class ReviewReply(models.Model):
    revision = models.ForeignKey(
        ReviewRevision,
        on_delete=models.PROTECT,
        related_name="replies",
        verbose_name=_("Review revision"),
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, verbose_name=_("Manager")
    )
    body = models.TextField(_("Reply"), max_length=2000)
    created_at = models.DateTimeField(_("Time"), auto_now_add=True)

    class Meta:
        verbose_name = _("Management reply")
        verbose_name_plural = _("Management replies")
        ordering = ["-pk"]

    def __str__(self):
        digits = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
        review = getattr(getattr(self, "revision", None), "review", None)
        record = str(self.pk or gettext("Unsaved")).translate(digits)
        review_id = str(getattr(review, "pk", None) or gettext("Unknown")).translate(digits)
        title = getattr(review, "product_title", None) or gettext("Unknown product")
        return gettext("Management reply %(record)s — Review %(review)s — %(product)s") % {
            "record": record,
            "review": review_id,
            "product": title,
        }
