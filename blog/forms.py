from django import forms
from django.utils.html import strip_tags

from .models import Comment


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["name", "body"]
        labels = {"name": "الاسم", "body": "التعليق"}
        widgets = {
            "name": forms.TextInput(attrs={"maxlength": 80}),
            "body": forms.Textarea(
                attrs={"rows": 4, "maxlength": 1000, "placeholder": "اكتب تعليقاً..."}
            ),
        }

    def clean_name(self):
        name = " ".join(self.cleaned_data["name"].split())
        if not name:
            raise forms.ValidationError("اكتب اسمك.")
        return name

    def clean_body(self):
        body = strip_tags(self.cleaned_data["body"]).strip()
        if not body:
            raise forms.ValidationError("اكتب التعليق.")
        return body
