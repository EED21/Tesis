# config/admin/users.py
from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.admin import StackedInline
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from config.models.users import Profile  # Importación corregida


class ProfileInline(StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = "Perfil"
    fields = ("phone_number", "ci", "image")


class CustomUserAdmin(BaseUserAdmin):
    inlines = (ProfileInline,)
    fieldsets = (
        (None, {"fields": ("username", "password")}),
        ("Información Personal", {"fields": ("first_name", "last_name", "email")}),
        (
            "Permisos y Grupos",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
                "classes": ("collapse",),
            },
        ),
        (
            "Fechas Importantes",
            {
                "fields": ("last_login", "date_joined"),
                "classes": ("collapse",),
            },
        ),
    )
    list_display = ("username", "email", "first_name", "last_name", "is_staff")


class ProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "phone_number", "ci"]
    search_fields = ["user__username", "phone_number", "ci"]
    list_filter = ["user__is_active"]
