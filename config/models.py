from django.db import models
from django.contrib.auth.models import User  # Si ya tienes un modelo para los usuarios
from django.utils import timezone
from django.core.exceptions import ValidationError


class ImportacionExcel(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    nombre_archivo = models.CharField(max_length=255)
    fecha_importacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre_archivo} - {self.usuario.username} - {self.fecha_importacion}"


# Empleados
class Empleado(models.Model):
    id_expediente = models.CharField(
        max_length=100, unique=True, verbose_name="ID Expediente"
    )
    nombre = models.CharField(max_length=100, verbose_name="Nombre")
    apellido_1 = models.CharField(max_length=100, verbose_name="Primer Apellido")
    apellido_2 = models.CharField(
        max_length=100, blank=True, null=True, verbose_name="Segundo Apellido"
    )  # Campo opcional
    # combertir a choice field
    categoria_docente = models.CharField(
        max_length=100, blank=True, null=True, verbose_name="Categoría Docente"
    )
    # cambiar categoria docente por tipo

    def __str__(self):
        # Retorna el ID de expediente y el nombre completo
        return f"({self.id_expediente}) {self.nombre} {self.apellido_1} {self.apellido_2 or ''}".strip()

    def nombre_completo(self):
        return f"{self.nombre} {self.apellido_1} {self.apellido_2 or ''}".strip()

    nombre_completo.short_description = "Nombre y apellidos"

    class Meta:
        verbose_name = "Empleado"
        verbose_name_plural = "Empleados"


# Unidad Organizativa
class Area(models.Model):
    nombre_area = models.CharField(max_length=100, verbose_name="Nombre del Área")
    empleados = models.ManyToManyField(
        Empleado, related_name="areas", verbose_name="Empleados"
    )

    def __str__(self):
        return self.nombre_area

    @property
    def empleados_sin_area(self):
        return Empleado.objects.filter(areas=None)


# Sobrecarga
class Sobrecarga(models.Model):
    area = models.ForeignKey(
        Area, on_delete=models.CASCADE, related_name="sobrecargas", verbose_name="Área"
    )
    empleado = models.ForeignKey(
        Empleado,
        on_delete=models.CASCADE,
        related_name="sobrecargas",
        verbose_name="Empleado",
    )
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
        return [
            self.actividad_1,
            self.actividad_2,
            self.actividad_3,
            self.actividad_4,
            self.actividad_5,
            self.actividad_6,
            self.actividad_7,
            self.actividad_8,
            self.actividad_9,
            self.actividad_10,
            self.actividad_11,
            self.actividad_12,
            self.actividad_13,
            self.actividad_14,
        ]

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

        # Validaciones según el tipo de empleado
        if self.empleado.tipo == "Profesor Auxiliar":
            if any(
                [
                    self.actividad_11 > 0,
                    self.actividad_12 > 0,
                    self.actividad_13 > 0,
                    self.actividad_14 > 0,
                ]
            ):
                raise ValidationError(
                    "Los profesores auxiliares no pueden tener horas en las actividades 11 a 14."
                )

        elif self.empleado.tipo == "Instructor":
            if self.actividad_10 > 8:
                raise ValidationError(
                    "Los instructores solo pueden tener hasta 8 horas en la actividad 10."
                )

        elif self.empleado.tipo in ["Asistente", "Instructor"]:
            if any(
                [
                    self.actividad_11 > 16,
                    self.actividad_12 > 16,
                    self.actividad_13 > 16,
                    self.actividad_14 > 16,
                ]
            ):
                raise ValidationError(
                    "Asistentes e instructores solo pueden tener hasta 16 horas en las actividades 11 a 14."
                )

    class Meta:
        verbose_name = "Sobrecarga"
        verbose_name_plural = "Sobrecargas"


class EmpleadoBaja(models.Model):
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


class ActionLog(models.Model):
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


class AcademicPeriod(models.Model):
    name = models.CharField(
        max_length=100, verbose_name="Nombre del período académico"
    )  # Ej: "2023-2024"
    start_date = models.DateField(verbose_name="Fecha de inicio")
    end_date = models.DateField(verbose_name="Fecha de fin")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Período Académico"
        verbose_name_plural = "Períodos Académicos"
