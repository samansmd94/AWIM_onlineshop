from django.db import models
from django.utils.translation import gettext_lazy as _


class Province(models.Model):
    name = models.CharField(_("Province name"), max_length=100, unique=True)

    is_active = models.BooleanField(_("Active"), default=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["name"]
        verbose_name = _("Province")
        verbose_name_plural = _("Provinces")


class City(models.Model):
    province = models.ForeignKey(Province, on_delete=models.PROTECT, verbose_name=_("Province"))
    name = models.CharField(_("City name"), max_length=100)

    is_active = models.BooleanField(_("Active"), default=True)

    def __str__(self):
        return f"{self.province}، {self.name}"

    class Meta:
        ordering = ["province__name", "name"]
        constraints = [
            models.UniqueConstraint(fields=["province", "name"], name="shipping_unique_city")
        ]
        verbose_name = _("City")
        verbose_name_plural = _("Cities")


class ProvinceRate(models.Model):
    province = models.OneToOneField(Province, on_delete=models.PROTECT, verbose_name=_("Province"))
    enabled = models.BooleanField(_("Shipping permitted"), default=True)
    fee = models.PositiveIntegerField(_("Shipping cost (Toman)"))
    free_threshold = models.PositiveIntegerField(
        _("Free shipping threshold"), null=True, blank=True
    )
    estimate = models.CharField(_("Estimated shipping time"), max_length=150, blank=True)

    def __str__(self):
        return self.province.name

    class Meta:
        verbose_name = _("Province rate")
        verbose_name_plural = _("Province rates")


class CityRate(models.Model):
    city = models.OneToOneField(City, on_delete=models.PROTECT, verbose_name=_("City"))
    enabled = models.BooleanField(_("Shipping permitted"), default=True)
    fee = models.PositiveIntegerField(_("Shipping cost (Toman)"))
    free_threshold = models.PositiveIntegerField(
        _("Free shipping threshold"), null=True, blank=True
    )
    estimate = models.CharField(_("Estimated shipping time"), max_length=150, blank=True)

    def __str__(self):
        return f"{self.city.name} — {self.city.province.name}"

    class Meta:
        verbose_name = _("City rate")
        verbose_name_plural = _("City rates")
