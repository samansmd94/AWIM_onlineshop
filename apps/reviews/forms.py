from django import forms
from django.utils.text import format_lazy
from django.utils.translation import gettext_lazy as _
from django.utils.translation import ngettext_lazy


class ReviewForm(forms.Form):
    rating = forms.TypedChoiceField(
        label=_("Rating"),
        choices=[
            (i, format_lazy(ngettext_lazy("{rating} star", "{rating} stars", i), rating=i))
            for i in range(1, 6)
        ],
        coerce=int,
        widget=forms.RadioSelect,
        error_messages={
            "required": _("Select a rating."),
            "invalid_choice": _("Select a valid rating."),
        },
    )
    title = forms.CharField(label=_("Review title (optional)"), max_length=120, required=False)
    body = forms.CharField(
        label=_("Review text (optional)"),
        max_length=2000,
        required=False,
        widget=forms.Textarea(attrs={"rows": 5}),
    )
