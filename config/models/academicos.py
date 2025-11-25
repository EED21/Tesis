from django.db import models
from .base import BaseModel


class AcademicPeriod(BaseModel):
    name = models.CharField(max_length=100, verbose_name="Nombre del período académico")
    start_date = models.DateField(verbose_name="Fecha de inicio")
    end_date = models.DateField(verbose_name="Fecha de fin")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Período Académico"
        verbose_name_plural = "Períodos Académicos"
