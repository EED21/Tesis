# config/admin/empleados.py
from django.contrib import admin
from django.urls import path
from django.utils.html import format_html
from config.models.empleados import (
    Empleado,
    EmpleadoDocente,
    EmpleadoNoDocente,
    EmpleadoBaja,
)
from config.models.base import ImportacionExcel
from config.filters.empleados import CategoriaDocenteFilter
from config.config.employed.views import import_employed


class EmpleadoAdmin(admin.ModelAdmin):
    list_display = ["id_expediente", "nombre_completo", "categoria_docente_display"]
    list_per_page = 10
    search_fields = ["nombre", "apellido_1", "apellido_2", "categoria_docente"]
    list_filter = [CategoriaDocenteFilter, "nombre"]

    def categoria_docente_display(self, obj):
        if not obj.categoria_docente or obj.categoria_docente == "nan":
            return format_html('<span style="color: red;">Sin categoría</span>')
        return obj.categoria_docente

    categoria_docente_display.admin_order_field = "categoria_docente"
    categoria_docente_display.short_description = "Categoría Docente"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                "importar-empleados/",
                self.admin_site.admin_view(import_employed),
                name="importar_empleados",
            ),
        ]
        return custom_urls + urls

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        extra_context["importar_excel_url"] = self.get_importar_excel_url()
        extra_context["importaciones"] = ImportacionExcel.objects.all()
        return super().changelist_view(request, extra_context=extra_context)

    def get_importar_excel_url(self):
        return "/admin/config/empleado/importar-empleados/"

    def has_add_permission(self, request):
        return False


class EmpleadoBajaAdmin(admin.ModelAdmin):
    list_display = ["id_expediente", "nombre_completo", "categoria_docente_display"]

    def categoria_docente_display(self, obj):
        if not obj.categoria_docente or obj.categoria_docente == "nan":
            return format_html('<span style="color: red;">Sin categoría</span>')
        return obj.categoria_docente

    categoria_docente_display.admin_order_field = "categoria_docente"
    categoria_docente_display.short_description = "Categoría Docente"


class EmpleadoDocenteAdmin(admin.ModelAdmin):
    list_display = ["id_expediente", "nombre_completo", "categoria_docente"]
    list_filter = ["categoria_docente"]
    search_fields = ["id_expediente", "nombre", "apellido_1"]


class EmpleadoNoDocenteAdmin(admin.ModelAdmin):
    list_display = ["id_expediente", "nombre_completo", "categoria_no_docente"]
    list_filter = ["categoria_no_docente"]
    search_fields = ["id_expediente", "nombre", "apellido_1"]
