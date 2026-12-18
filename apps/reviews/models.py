from django.conf import settings
from django.db import models
from django.db.models import Q


class Review(models.Model):
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, verbose_name="مشتری"
    )
    product = models.ForeignKey(
        "catalog.Product",
        null=True,
        on_delete=models.SET_NULL,
        related_name="reviews",
        verbose_name="محصول",
    )
    historical_product_id = models.PositiveBigIntegerField(null=True, editable=False)
    evidence = models.ForeignKey(
        "orders.OrderItem", on_delete=models.PROTECT, verbose_name="مدرک خرید"
    )
    published = models.ForeignKey(
        "ReviewRevision",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="+",
        verbose_name="نسخه منتشر شده",
    )
    withdrawn_at = models.DateTimeField("زمان پس گرفتن", null=True, blank=True)
    created_at = models.DateTimeField("تاریخ ثبت", auto_now_add=True)
    updated_at = models.DateTimeField("آخرین تغییر", auto_now=True)

    class Meta:
        verbose_name = "نظر مشتری"
        verbose_name_plural = "نظرات مشتریان"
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
        return f"نظر درباره {self.product_title}"


class ReviewRevision(models.Model):
    class State(models.TextChoices):
        PENDING = "pending", "در انتظار تأیید"
        APPROVED = "approved", "منتشر شده"
        REJECTED = "rejected", "رد شده"
        SUPERSEDED = "superseded", "نسخه قبلی"

    review = models.ForeignKey(
        Review, on_delete=models.PROTECT, related_name="revisions", verbose_name="نظر"
    )
    rating = models.PositiveSmallIntegerField("امتیاز")
    title = models.CharField("عنوان", max_length=120, blank=True)
    body = models.TextField("متن نظر", max_length=2000, blank=True)
    state = models.CharField("وضعیت", max_length=12, choices=State.choices, default=State.PENDING)
    created_at = models.DateTimeField("زمان ثبت", auto_now_add=True)
    approved_at = models.DateTimeField("زمان تأیید", null=True, blank=True)

    class Meta:
        verbose_name = "نسخه نظر"
        verbose_name_plural = "نسخه‌های نظر"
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
        return f"نسخه {self.pk} — {self.get_state_display()}"


class ReviewModerationHistory(models.Model):
    review = models.ForeignKey(
        Review, on_delete=models.PROTECT, related_name="history", verbose_name="نظر"
    )
    revision = models.ForeignKey(
        ReviewRevision, on_delete=models.PROTECT, null=True, verbose_name="نسخه"
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, verbose_name="کاربر"
    )
    evidence = models.ForeignKey(
        "orders.OrderItem", on_delete=models.PROTECT, null=True, verbose_name="مدرک خرید بررسی شده"
    )
    action = models.CharField("عملیات", max_length=20)
    reason = models.TextField("دلیل داخلی", blank=True)
    created_at = models.DateTimeField("زمان", auto_now_add=True)

    class Meta:
        verbose_name = "سابقه بررسی"
        verbose_name_plural = "سوابق بررسی"

    def __str__(self):
        digits = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
        action = {
            "submit": "ثبت نظر",
            "approve": "تأیید نظر",
            "reject": "رد نظر",
            "restore": "بازگردانی نظر",
            "hide": "پنهان کردن نظر",
            "reply": "ثبت پاسخ مدیریت",
            "remove_reply": "حذف پاسخ مدیریت",
            "withdraw": "پس گرفتن نظر",
            "invalidate": "لغو اعتبار نظر",
            "evidence": "ثبت مدرک خرید معتبر دیگر",
        }.get(self.action, "عملیات نامشخص")
        record = str(self.pk or "ثبت‌نشده").translate(digits)
        review_id = str(self.review_id or "نامشخص").translate(digits)
        title = getattr(getattr(self, "review", None), "product_title", None) or "محصول نامشخص"
        return f"سابقه بررسی شماره {record} — نظر شماره {review_id} — {action} — {title}"


class ReviewReply(models.Model):
    revision = models.ForeignKey(
        ReviewRevision, on_delete=models.PROTECT, related_name="replies", verbose_name="نسخه نظر"
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, verbose_name="مدیر"
    )
    body = models.TextField("پاسخ", max_length=2000)
    created_at = models.DateTimeField("زمان", auto_now_add=True)

    class Meta:
        verbose_name = "پاسخ مدیریت"
        verbose_name_plural = "پاسخ‌های مدیریت"
        ordering = ["-pk"]

    def __str__(self):
        digits = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
        review = getattr(getattr(self, "revision", None), "review", None)
        record = str(self.pk or "ثبت‌نشده").translate(digits)
        review_id = str(getattr(review, "pk", None) or "نامشخص").translate(digits)
        title = getattr(review, "product_title", None) or "محصول نامشخص"
        return f"پاسخ مدیریت شماره {record} — نظر شماره {review_id} — {title}"
