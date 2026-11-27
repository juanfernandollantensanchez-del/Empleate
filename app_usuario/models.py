from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver


class Usuario(AbstractUser):
    ROLES = (
        ('candidato', 'Candidato'),
        ('empresa', 'Empresa'),
        ('admin', 'Administrador'),
    )
    telefono = models.CharField(max_length=20, blank=True, null=True)
    direccion = models.CharField(max_length=200, blank=True, null=True)
    edad = models.IntegerField(blank=True, null=True)
    profesion_oficio = models.CharField(max_length=150, blank=True, null=True)
    rol = models.CharField(max_length=20, choices=ROLES, default='candidato')
    estado = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.username})"


@receiver(post_save, sender=Usuario)
def sync_usuario_guardado(sender, instance, **kwargs):
    from .firebase_users import sincronizar_usuario_firebase
    password_plana = getattr(instance, '_password_plana', None)
    sincronizar_usuario_firebase(instance, password_plana=password_plana)


@receiver(post_delete, sender=Usuario)
def sync_usuario_eliminado(sender, instance, **kwargs):
    from .firebase_users import eliminar_usuario_firebase
    eliminar_usuario_firebase(instance)