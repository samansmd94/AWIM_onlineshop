from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.catalog.models import localized_content


class StoreSettings(models.Model):
    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)
    name = models.CharField(_("Store display name"), max_length=90, blank=True)
    name_en = models.CharField(_("English name"), max_length=90, blank=True)
    description = models.TextField(_("Description"), blank=True)
    description_en = models.TextField(_("English description"), blank=True)
    contact = models.CharField(_("Business contact"), max_length=200, blank=True)
    support = models.CharField(_("Customer support"), max_length=200, blank=True)
    address = models.TextField(_("Address"), blank=True)
    social = models.URLField(_("Social network link"), blank=True)
    hours = models.CharField(_("Business hours"), max_length=180, blank=True)
    announcement = models.CharField(_("Announcement"), max_length=300, blank=True)
    announcement_en = models.CharField(_("English announcement"), max_length=300, blank=True)
    suspended = models.BooleanField(_("Suspend new purchases"), default=False)

    class Meta:
        verbose_name = verbose_name_plural = _("Store settings")
        constraints = [models.CheckConstraint(condition=models.Q(pk=1), name="only_store")]

    @property
    def display_name(self):
        return localized_content(self, "name") or _("AWIM")

    @property
    def display_description(self):
        return localized_content(self, "description")

    @property
    def notice(self):
        return localized_content(self, "announcement")

    def __str__(self):
        return str(self.display_name)


class PolicyRevision(models.Model):
    page = models.CharField(
        _("Page"),
        max_length=16,
        choices=[
            ("about", _("About us")),
            ("contact", _("Contact us")),
            ("faq", _("Frequently asked questions")),
            ("shipping", _("Order shipping")),
            ("returns", _("Product returns")),
            ("privacy", _("Privacy")),
            ("terms", _("Terms of use")),
        ],
    )
    body = models.TextField(_("Persian content"))
    body_en = models.TextField(_("English content"), blank=True)
    published = models.BooleanField(_("Publish this revision"), default=False)
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        editable=False,
        verbose_name=_("Staff member"),
    )
    created_at = models.DateTimeField(_("Time created"), auto_now_add=True)

    class Meta:
        verbose_name = _("Policy revision")
        verbose_name_plural = _("Policy revisions")
        ordering = ("-pk",)
        permissions = [("publish_policy", "Publish store policies")]

    def __str__(self):
        return str(self.get_page_display())


class FormerSlug(models.Model):
    slug = models.SlugField(unique=True, allow_unicode=True)
    product_id = models.PositiveBigIntegerField()
    original_created_at = models.DateTimeField()

    class Meta:
        default_permissions = ()
