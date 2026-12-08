from django import forms
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError

from .models import Contacto


class InicioSesionForm(forms.Form):
    username = forms.CharField(
        label="Nombre de usuario",
        widget=forms.TextInput(attrs={
            "placeholder": "Nombre de usuario",
            "autocomplete": "username",
        }),
    )
    email = forms.EmailField(
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={
            "placeholder": "Correo electrónico",
            "autocomplete": "email",
        }),
    )
    password = forms.CharField(
        label="Contraseña",
        strip=False,
        widget=forms.PasswordInput(attrs={
            "placeholder": "Contraseña",
            "autocomplete": "current-password",
        }),
    )

    def __init__(self, *args, request=None, **kwargs):
        self.request = request
        self.user_cache = None
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get("username")
        email = cleaned_data.get("email")
        password = cleaned_data.get("password")

        if username and email and password:
            user = authenticate(
                self.request,
                username=username,
                password=password,
            )
            if user is None or user.email.casefold() != email.casefold():
                raise ValidationError("Usuario, correo o contraseña incorrectos.")
            self.user_cache = user

        return cleaned_data

    def get_user(self):
        return self.user_cache


class CrearCuentaForm(UserCreationForm):
    email = forms.EmailField(
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={
            "placeholder": "Correo electrónico",
            "autocomplete": "email",
        }),
    )

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ("username", "email")
        widgets = {
            "username": forms.TextInput(attrs={
                "placeholder": "Nombre de usuario",
                "autocomplete": "username",
            }),
        }

    def clean_email(self):
        email = self.cleaned_data["email"].strip()
        if get_user_model().objects.filter(email__iexact=email).exists():
            raise ValidationError("Ya existe una cuenta con este correo electrónico.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


class ContactoForm(forms.ModelForm):
    class Meta:
        model = Contacto
        fields = ["nombre", "correo", "telefono", "mensaje"]
        widgets = {
            "nombre": forms.TextInput(attrs={"placeholder": "Tu nombre"}),
            "correo": forms.EmailInput(attrs={"placeholder": "correo@ejemplo.com"}),
            "telefono": forms.TextInput(attrs={"placeholder": "Teléfono (opcional)"}),
            "mensaje": forms.Textarea(attrs={"rows": 5, "placeholder": "Escribe tu mensaje"}),
        }
