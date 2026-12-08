from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver

from .models import RegistroInicioSesion


@receiver(user_logged_in)
def registrar_inicio_sesion(sender, request, user, **kwargs):
    RegistroInicioSesion.objects.create(
        usuario=user,
        nombre_usuario=user.get_username(),
    )
