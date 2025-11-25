# config/admin/areas.py
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from config.models.areas import Area, Sobrecarga


class AreaAdmin(admin.ModelAdmin):
    list_display = ("nombre_area", "agregar_empleados_button")
    exclude = ("empleados",)

    def agregar_empleados_button(self, obj):
        url = reverse("agregar_empleados", args=[obj.pk])
        return format_html(
            '<a href="{}" class="btn btn-success" title="Agregar Empleados" '
            'data-bs-toggle="tooltip" data-bs-placement="top">'
            '<i class="fas fa-user-plus"></i></a>',
            url,
        )

    agregar_empleados_button.short_description = "Opciones"


class SobrecargaAdmin(admin.ModelAdmin):
    list_display = ["empleado", "area", "fecha", "total_horas_trabajadas"]
    list_filter = ["area", "fecha"]
    search_fields = ["empleado__nombre", "empleado__apellido_1"]
