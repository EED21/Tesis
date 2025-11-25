from django.db import models
from django.core.exceptions import ValidationError
from .base import BaseModel
from .empleados import Empleado


class Area(BaseModel):
    nombre_area = models.CharField(max_length=100, verbose_name="Nombre del Área")
    empleados = models.ManyToManyField(
        Empleado, related_name="areas", verbose_name="Empleados"
    )

    def __str__(self):
        return self.nombre_area

    @property
    def empleados_sin_area(self):
        return Empleado.objects.filter(areas=None)


class Sobrecarga(BaseModel):
    area = models.ForeignKey(
        Area, on_delete=models.CASCADE, related_name="sobrecargas", verbose_name="Área"
    )
    empleado = models.ForeignKey(
        Empleado,
        on_delete=models.CASCADE,
        related_name="sobrecargas",
        verbose_name="Empleado",
    )

    # Campos de actividades
    actividad_1 = models.PositiveIntegerField(
        default=0, verbose_name="Horas Actividad 1"
    )
    actividad_2 = models.PositiveIntegerField(
        default=0, verbose_name="Horas Actividad 2"
    )
    actividad_3 = models.PositiveIntegerField(
        default=0, verbose_name="Horas Actividad 3"
    )
    actividad_4 = models.PositiveIntegerField(
        default=0, verbose_name="Horas Actividad 4"
    )
    actividad_5 = models.PositiveIntegerField(
        default=0, verbose_name="Horas Actividad 5"
    )
    actividad_6 = models.PositiveIntegerField(
        default=0, verbose_name="Horas Actividad 6"
    )
    actividad_7 = models.PositiveIntegerField(
        default=0, verbose_name="Horas Actividad 7"
    )
    actividad_8 = models.PositiveIntegerField(
        default=0, verbose_name="Horas Actividad 8"
    )
    actividad_9 = models.PositiveIntegerField(
        default=0, verbose_name="Horas Actividad 9"
    )
    actividad_10 = models.PositiveIntegerField(
        default=0, verbose_name="Horas Actividad 10"
    )
    actividad_11 = models.PositiveIntegerField(
        default=0, verbose_name="Horas Actividad 11"
    )
    actividad_12 = models.PositiveIntegerField(
        default=0, verbose_name="Horas Actividad 12"
    )
    actividad_13 = models.PositiveIntegerField(
        default=0, verbose_name="Horas Actividad 13"
    )
    actividad_14 = models.PositiveIntegerField(
        default=0, verbose_name="Horas Actividad 14"
    )

    total_horas_trabajadas = models.PositiveIntegerField(
        default=0, verbose_name="Total de Horas Trabajadas (THP)"
    )
    horas_sobrecarga = models.PositiveIntegerField(
        default=0, verbose_name="Horas de Sobrecarga (HSP)"
    )
    fecha = models.DateField(auto_now_add=True, verbose_name="Fecha de Registro")

    def __str__(self):
        return f"Sobrecarga de {self.empleado.nombre_completo()} en {self.area.nombre_area} - {self.fecha}"

    @property
    def month(self):
        return self.fecha.month

    @property
    def year(self):
        return self.fecha.year

    def actividades(self):
        return [getattr(self, f"actividad_{i}") for i in range(1, 15)]

    @property
    def month_year(self):
        month_names = [
            "",
            "Enero",
            "Febrero",
            "Marzo",
            "Abril",
            "Mayo",
            "Junio",
            "Julio",
            "Agosto",
            "Septiembre",
            "Octubre",
            "Noviembre",
            "Diciembre",
        ]
        return f"{month_names[self.month]} - {self.year}"

    def clean(self):
        super().clean()
        # Tus validaciones existentes aquí...

    class Meta:
        verbose_name = "Sobrecarga"
        verbose_name_plural = "Sobrecargas"
