from pathlib import Path

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Feedback


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(label="Электронная почта")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")


class MessageForm(forms.Form):
    text = forms.CharField(label="Сообщение", max_length=3000, required=False)
    file = forms.FileField(label="Вложение", required=False)

    def clean_file(self):
        upload = self.cleaned_data.get("file")
        if upload:
            if Path(upload.name).suffix.lower() not in {".doc", ".docx", ".pdf", ".xls", ".odt"}:
                raise forms.ValidationError("Выберите документ DOC, DOCX, PDF, XLS или ODT.")
            if upload.size > 5 * 1024 * 1024 or len(upload.name) > 200:
                raise forms.ValidationError("Максимальный размер — 5 МБ, длина имени — 200 символов.")
        return upload

    def clean(self):
        values = super().clean()
        if not values.get("text") and not values.get("file"):
            raise forms.ValidationError("Введите текст или прикрепите документ.")
        return values


class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ("email", "body")
