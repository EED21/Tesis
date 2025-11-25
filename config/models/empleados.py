from django.db import models
from .base import BaseModel


class Empleado(BaseModel):
    TIPO_EMPLEADO = [
        ("DOCENTE", "Docente"),
        ("NO_DOCENTE", "No Docente"),
    ]

    id_expediente = models.CharField(
        max_length=100, unique=True, verbose_name="ID Expediente"
    )
    nombre = models.CharField(max_length=100, verbose_name="Nombre")
    apellido_1 = models.CharField(max_length=100, verbose_name="Primer Apellido")
    apellido_2 = models.CharField(
        max_length=100, blank=True, null=True, verbose_name="Segundo Apellido"
    )
    tipo_empleado = models.CharField(
        max_length=20, choices=TIPO_EMPLEADO, verbose_name="Tipo de Empleado"
    )

    def __str__(self):
        return f"({self.id_expediente}) {self.nombre} {self.apellido_1} {self.apellido_2 or ''}".strip()

    def nombre_completo(self):
        return f"{self.nombre} {self.apellido_1} {self.apellido_2 or ''}".strip()

    nombre_completo.short_description = "Nombre y apellidos"

    class Meta:
        verbose_name = "Empleado"
        verbose_name_plural = "Empleados"


class EmpleadoDocente(Empleado):
    categoria_docente = models.CharField(
        max_length=100, verbose_name="Categoría Docente"
    )

    def save(self, *args, **kwargs):
        self.tipo_empleado = "DOCENTE"
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Empleado Docente"
        verbose_name_plural = "Empleados Docentes"


class EmpleadoNoDocente(Empleado):
    categoria_no_docente = models.CharField(
        max_length=100, verbose_name="Categoría No Docente"
    )

    def save(self, *args, **kwargs):
        self.tipo_empleado = "NO_DOCENTE"
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Empleado No Docente"
        verbose_name_plural = "Empleados No Docentes"


class EmpleadoBaja(BaseModel):
    id_expediente = models.CharField(max_length=50, unique=True)
    nombre = models.CharField(max_length=100)
    apellido_1 = models.CharField(max_length=100)
    apellido_2 = models.CharField(max_length=100, blank=True, null=True)
    categoria_docente = models.CharField(max_length=100, blank=True, null=True)

    def nombre_completo(self):
        return f"{self.nombre} {self.apellido_1} {self.apellido_2}"

    nombre_completo.short_description = "Nombre y apellidos"

    class Meta:
        verbose_name = "Empleados de baja"
        verbose_name_plural = "Empleados de baja"
