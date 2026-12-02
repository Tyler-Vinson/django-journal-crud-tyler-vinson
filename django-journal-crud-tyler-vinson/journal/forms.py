from django import forms

from .models import JournalEntry


class JournalEntryForm(forms.ModelForm):
    class Meta:
        model = JournalEntry
        fields = ("title", "body")
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Entry title"}),
            "body": forms.Textarea(
                attrs={"placeholder": "Write your thoughts...", "rows": 8}
            ),
        }

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if not title:
            raise forms.ValidationError("A title is required.")
        return title

    def clean_body(self):
        body = self.cleaned_data["body"].strip()
        if not body:
            raise forms.ValidationError("An entry cannot be empty.")
        return body
