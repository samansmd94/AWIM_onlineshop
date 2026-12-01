import uuid

from django.db import models


class OtpScope(models.Model):
    key = models.CharField(max_length=80, primary_key=True)

    class Meta:
        verbose_name = "محدودهٔ درخواست رمز"
        verbose_name_plural = "محدوده‌های درخواست رمز"


class OtpChallenge(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    mobile = models.CharField(max_length=11, db_index=True)
    network_key = models.CharField(max_length=64, db_index=True)
    digest = models.CharField(max_length=64)
    created_at = models.DateTimeField(db_index=True)
    expires_at = models.DateTimeField()
    attempts = models.PositiveSmallIntegerField(default=0)
    closed = models.BooleanField(default=False)
    consumed_at = models.DateTimeField("زمان مصرف رمز", null=True, blank=True)

    class Meta:
        verbose_name = "درخواست رمز یک‌بارمصرف"
        verbose_name_plural = "درخواست‌های رمز یک‌بارمصرف"


class OtpFailure(models.Model):
    mobile = models.CharField(max_length=11)
    created_at = models.DateTimeField()

    class Meta:
        indexes = [models.Index(fields=["mobile", "created_at"])]
        verbose_name = "تلاش ناموفق ورود"
        verbose_name_plural = "تلاش‌های ناموفق ورود"
