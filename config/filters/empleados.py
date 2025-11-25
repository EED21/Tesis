# config/filters/empleados.py
from django.contrib.admin import SimpleListFilter
from django.utils.html import format_html


class CategoriaDocenteFilter(SimpleListFilter):
    title = "Categoría Docente"
    parameter_name = "categoria_docente"

    def lookups(self, request, model_admin):
        categorias = model_admin.model.objects.values_list(
            "categoria_docente", flat=True
        ).distinct()
        lookups = []

        if any(cat is None or cat == "" or cat == "nan" for cat in categorias):
            lookups.append(("sin_categoria", "Sin categoría"))

        for categoria in categorias:
            if categoria and categoria != "nan":
                lookups.append((categoria, categoria))

        return lookups

    def queryset(self, request, queryset):
        if self.value() == "sin_categoria":
            return (
                queryset.filter(categoria_docente__isnull=True)
                | queryset.filter(categoria_docente="")
                | queryset.filter(categoria_docente="nan")
            )
        if self.value():
            return queryset.filter(categoria_docente=self.value())
        return queryset
