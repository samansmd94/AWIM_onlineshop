from django import forms
from django.contrib.admin.forms import AdminAuthenticationForm
from django.utils.translation import gettext_lazy as _

from .mobile import MOBILE_HELP_TEXT, normalize_mobile


class MobileFormField(forms.CharField):
    def __init__(self, *, autocomplete="tel", **kwargs):
        super().__init__(
            label=_("شماره موبایل"),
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
