from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class ImportacionExcel(BaseModel):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    nombre_archivo = models.CharField(max_length=255)
    fecha_importacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre_archivo} - {self.usuario.username} - {self.fecha_importacion}"


class ActionLog(BaseModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Usuario")
    action_type = models.CharField(max_length=50, verbose_name="Tipo de acción")
    model_name = models.CharField(max_length=50, verbose_name="Nombre del modelo")
    object_id = models.PositiveIntegerField(verbose_name="ID del objeto")
    change_message = models.TextField(blank=True, verbose_name="Mensaje de cambio")
    timestamp = models.DateTimeField(default=timezone.now, verbose_name="Fecha y hora")

    class Meta:
        verbose_name = "Registro de acción"
        verbose_name_plural = "Registros de acciones"

    def __str__(self):
        return (
            f"{self.user} - {self.action_type} - {self.model_name} - {self.timestamp}"
        )
