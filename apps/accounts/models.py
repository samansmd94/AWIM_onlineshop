from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from .mobile import DOMESTIC_MOBILE_PATTERN, MOBILE_HELP_TEXT, canonical_mobile, normalize_mobile
from .otp_models import OtpChallenge, OtpFailure, OtpScope  # noqa: F401


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, mobile, password, **extra_fields):
        mobile = normalize_mobile(mobile)
        if extra_fields.get("email"):
            extra_fields["email"] = self.normalize_email(extra_fields["email"])
        user = self.model(mobile=mobile, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, mobile, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(mobile, password, **extra_fields)

    def create_superuser(self, mobile, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        if extra_fields["is_staff"] is not True or extra_fields["is_superuser"] is not True:
            raise ValueError("A superuser must be staff and have superuser permissions.")
        if not password:
            raise ValueError("A superuser must have a password.")
        return self._create_user(mobile, password, **extra_fields)

    def _normalize_natural_key(self, mobile):
        try:
            return normalize_mobile(mobile)
        except ValidationError as exc:
            raise self.model.DoesNotExist from exc

    def get_by_natural_key(self, username):
        return super().get_by_natural_key(self._normalize_natural_key(username))

    async def aget_by_natural_key(self, username):
        return await super().aget_by_natural_key(self._normalize_natural_key(username))


class User(AbstractUser):
    username = None
    mobile = models.CharField(
        _("Mobile number"),
        max_length=11,
        unique=True,
        help_text=MOBILE_HELP_TEXT,
        validators=[canonical_mobile],
        error_messages={"unique": _("This mobile number is already registered.")},
    )
    mobile_verified_at = models.DateTimeField(null=True, blank=True, editable=False)

    USERNAME_FIELD = "mobile"
    REQUIRED_FIELDS = []

    objects = UserManager()

    def clean_fields(self, exclude=None):
        if "mobile" not in (exclude or ()):
            try:
                self.mobile = normalize_mobile(self.mobile)
            except ValidationError as exc:
                errors = {"mobile": exc.error_list}
                try:
                    super().clean_fields(exclude={*(exclude or ()), "mobile"})
                except ValidationError as other_errors:
                    errors.update(other_errors.error_dict)
                raise ValidationError(errors) from exc
        super().clean_fields(exclude=exclude)

    class Meta:
        verbose_name = _("User")
        verbose_name_plural = _("Users")
        constraints = [
            models.CheckConstraint(
                condition=models.Q(mobile__regex=DOMESTIC_MOBILE_PATTERN),
                name="accounts_user_canonical_mobile",
            )
        ]


postal_code_validator = RegexValidator(
    r"\A[0-9]{10}\Z", _("The postal code must contain ten digits.")
)


class Address(models.Model):
    owner = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="addresses", verbose_name=_("User")
    )
    recipient = models.CharField(_("Recipient name"), max_length=150)
    mobile = models.CharField(
        _("Recipient mobile number"), max_length=11, validators=[canonical_mobile]
    )
    city = models.ForeignKey("shipping.City", on_delete=models.PROTECT, verbose_name=_("City"))
    postal_code = models.CharField(
        _("Postal code"),
        max_length=10,
        validators=[postal_code_validator],
    )
    street = models.CharField(_("Full address"), max_length=400)
    is_default = models.BooleanField(_("Default shipping address"), default=False)

    class Meta:
        ordering = ["-is_default", "pk"]
        verbose_name = _("Address")
        verbose_name_plural = _("Addresses")
        constraints = [
            models.UniqueConstraint(
                fields=["owner"],
                condition=models.Q(is_default=True),
                name="accounts_one_default_address",
            )
        ]
