import re

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _

DOMESTIC_MOBILE_PATTERN = r"^09[0-9]{9}$"
MOBILE_HELP_TEXT = _("شماره موبایل ایران را وارد کنید. نمونه: 09123456789")
INVALID_MOBILE_MESSAGE = _("شماره موبایل معتبر ایران وارد کنید. نمونه: 09123456789")

canonical_mobile = RegexValidator(
    r"\A09[0-9]{9}\Z", message=INVALID_MOBILE_MESSAGE, code="invalid_mobile"
)
_input_pattern = re.compile(r"(?:0|\+98|0098)(9[0-9]{9})")
_digit_translation = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")


def normalize_mobile(value):
    """Return a domestic ASCII mobile number from a supported input string."""
    if isinstance(value, str):
        match = _input_pattern.fullmatch(value.translate(_digit_translation).replace(" ", ""))
        if match:
            return "0" + match[1]
    raise ValidationError(INVALID_MOBILE_MESSAGE, code="invalid_mobile")
