from django import forms


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    widget = MultipleFileInput

    def clean(self, data, initial=None):
        if not data:
            return []
        if isinstance(data, (list, tuple)):
            return [super().clean(d, initial) for d in data]
        return [super().clean(data, initial)]


class PostCreateForm(forms.Form):
    description = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            "rows": 3,
            "placeholder": "Write something..."
        })
    )

    tags = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            "placeholder": "Tags (comma separated)..."
        })
    )

    images = MultipleImageField(required=False)
