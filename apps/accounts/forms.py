import re

from django import forms
from django.contrib.admin.forms import AdminAuthenticationForm
from django.utils.translation import gettext_lazy as _

from apps.shipping.models import City, Province

from .mobile import MOBILE_HELP_TEXT, ascii_digits, normalize_mobile
from .models import Address, User, postal_code_validator


class MobileFormField(forms.CharField):
    def __init__(self, *, autocomplete="tel", **kwargs):
        super().__init__(
            label=_("Mobile number"),
            help_text=MOBILE_HELP_TEXT,
            strip=False,
            widget=forms.TextInput(
                attrs={
                    "placeholder": "09123456789",
                    "dir": "ltr",
                    "inputmode": "tel",
                    "autocomplete": autocomplete,
                }
            ),
            **kwargs,
        )

    def to_python(self, value):
        value = super().to_python(value)
        return normalize_mobile(value) if value else value


class StaffAuthenticationForm(AdminAuthenticationForm):
    username = MobileFormField(autocomplete="username")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Django sets the browser limit from the stored field length.
        self.fields["username"].widget.attrs.pop("maxlength", None)


class OtpRequestForm(forms.Form):
    mobile = MobileFormField(autocomplete="username")


class OtpCodeForm(forms.Form):
    code = forms.CharField(
        label=_("One-time password"),
        help_text=_("Enter or paste all five code digits."),
        max_length=5,
        widget=forms.TextInput(
            attrs={
                "dir": "ltr",
                "inputmode": "numeric",
                "autocomplete": "one-time-code",
                "class": "otp-input",
            }
        ),
    )

    def clean_code(self):
        code = ascii_digits(self.cleaned_data["code"])
        if not re.fullmatch(r"[0-9]{5}", code):
            raise forms.ValidationError(_("Enter the five-digit code."))
        return code


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]


def active_cities(province):
    return City.objects.filter(province=province, province__is_active=True, is_active=True)


class CityChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return obj.name


class AddressForm(forms.ModelForm):
    province = forms.ModelChoiceField(
        label=_("Province"),
        queryset=Province.objects.filter(is_active=True),
        empty_label=_("Select province"),
    )
    city = CityChoiceField(
        label=_("City"),
        queryset=City.objects.none(),
        empty_label=_("Select a province first"),
        error_messages={"invalid_choice": _("Select a valid city for the selected province.")},
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial.setdefault("province", self.instance.city.province_id)
        raw_province = self.data.get("province") if self.is_bound else self.initial.get("province")
        try:
            province = self.fields["province"].clean(raw_province)
        except forms.ValidationError:
            return
        field = self.fields["city"]
        field.queryset = active_cities(province)
        field.empty_label = (
            _("Select city")
            if field.queryset.exists()
            else _("No cities are registered for this province")
        )

    mobile = MobileFormField()
    postal_code = forms.CharField(
        label=_("Postal code"),
        strip=False,
        help_text=_("Enter ten digits without spaces."),
        error_messages={"required": _("Enter your postal code.")},
        widget=forms.TextInput(
            attrs={"dir": "ltr", "inputmode": "numeric", "autocomplete": "postal-code"}
        ),
    )

    def clean_postal_code(self):
        value = ascii_digits(self.cleaned_data["postal_code"])
        postal_code_validator(value)
        return value

    class Meta:
        model = Address
        fields = ["recipient", "mobile", "province", "city", "postal_code", "street", "is_default"]
        widgets = {"street": forms.Textarea(attrs={"rows": 3})}
