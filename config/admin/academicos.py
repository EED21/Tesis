# config/admin/academicos.py
from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from config.models.academicos import AcademicPeriod
from config.models.base import ActionLog


def log_user_action(user, action_type, obj):
    ActionLog.objects.create(
        user=user,
        action_type=action_type,
        model_name=obj._meta.verbose_name,
        object_id=obj.pk,
        change_message=f"{action_type} {obj._meta.verbose_name} {obj}",
        timestamp=timezone.now(),
    )


class AcademicPeriodAdmin(admin.ModelAdmin):
    list_display = ("name", "start_date", "end_date", "edit_link", "delete_link")
    search_fields = ("name",)
    list_display_links = ("name",)

    def edit_link(self, obj):
        return format_html(
            '<a class="btn btn-warning btn-sm" href="{}" title="Editar"><i class="fas fa-edit"></i></a>',
            f"/admin/config/academicperiod/{obj.id}/change/",
        )

    def delete_link(self, obj):
        return format_html(
            '<a class="btn btn-danger btn-sm" href="{}" title="Eliminar"><i class="fas fa-trash-alt"></i></a>',
            f"/admin/config/academicperiod/{obj.id}/delete/",
        )

    def save_model(self, request, obj, form, change):
        action = "Actualizado" if change else "Creado"
        super().save_model(request, obj, form, change)
        log_user_action(request.user, action, obj)

    def delete_model(self, request, obj):
        log_user_action(request.user, "Eliminado", obj)
        super().delete_model(request, obj)

    edit_link.short_description = "Editar"
    delete_link.short_description = "Eliminar"
