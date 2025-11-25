from django.db import models
from django.contrib.auth.models import User
from .base import BaseModel


class Profile(BaseModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    image = models.ImageField(
        verbose_name="Logo", upload_to="profile_images/", blank=True, null=True
    )
    phone_number = models.CharField(
        verbose_name="Numero de Telefono", max_length=20, blank=True, null=True
    )
    ci = models.CharField(
        verbose_name="Carnet de Identidad", max_length=20, blank=True, null=True
    )

    def __str__(self):
        return f"Perfil de {self.user.username}"

    class Meta:
        verbose_name = "Perfil"
        verbose_name_plural = "Perfiles"
