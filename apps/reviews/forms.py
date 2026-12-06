from django import forms


class ReviewForm(forms.Form):
    rating = forms.TypedChoiceField(
        label="امتیاز",
        choices=[(i, f"{i} ستاره") for i in range(1, 6)],
        coerce=int,
        widget=forms.RadioSelect,
        error_messages={
            "required": "امتیاز را انتخاب کنید.",
            "invalid_choice": "امتیاز معتبر انتخاب کنید.",
        },
    )
    title = forms.CharField(label="عنوان نظر (اختیاری)", max_length=120, required=False)
    body = forms.CharField(
        label="متن نظر (اختیاری)",
        max_length=2000,
        required=False,
        widget=forms.Textarea(attrs={"rows": 5}),
    )
