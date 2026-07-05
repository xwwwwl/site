from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from captcha.fields import CaptchaField

class SingUpForm(UserCreationForm):
    captcha = CaptchaField()

    class Meta:
        model = User
        fields = ['username', 'password1', 'password2']

    def clean_username(self):
        username = self.cleaned_data.get('username')
        # Защита от зарезервированных имен
        reserved_names = ['admin', 'administrator', 'support', 'help']
        if username.lower() in reserved_names:
            raise forms.ValidationError('Это имя пользователя зарезервировано')
        return username