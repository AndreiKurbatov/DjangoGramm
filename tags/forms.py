from django import forms

class AddTagsForm(forms.Form):
    tags = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={
            "placeholder": "Tags (comma separated)..."
        })
    )