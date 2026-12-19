import uuid

from django.db import models
from django.utils.translation import gettext_lazy as _


class OtpScope(models.Model):
    key = models.CharField(max_length=80, primary_key=True)

    class Meta:
        verbose_name = _("Code request scope")
        verbose_name_plural = _("Code request scopes")


class OtpChallenge(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    mobile = models.CharField(max_length=11, db_index=True)
    network_key = models.CharField(max_length=64, db_index=True)
    digest = models.CharField(max_length=64)
    created_at = models.DateTimeField(db_index=True)
    expires_at = models.DateTimeField()
    attempts = models.PositiveSmallIntegerField(default=0)
    closed = models.BooleanField(default=False)
    consumed_at = models.DateTimeField(_("Code consumption time"), null=True, blank=True)

    class Meta:
        verbose_name = _("One-time password request")
        verbose_name_plural = _("One-time password requests")


class OtpFailure(models.Model):
    mobile = models.CharField(max_length=11)
    created_at = models.DateTimeField()

    class Meta:
        indexes = [models.Index(fields=["mobile", "created_at"])]
        verbose_name = _("Failed sign-in attempt")
        verbose_name_plural = _("Failed sign-in attempts")
