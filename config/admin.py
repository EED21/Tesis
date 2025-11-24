from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.admin import StackedInline, ModelAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .profile import Profile
from django.contrib.admin import SimpleListFilter
from django.urls import reverse
from django.urls import path
from django.utils.html import format_html
from django.utils import timezone
from .config.employed.views import import_employed
from .models import AcademicPeriod, ActionLog, Empleado,\
    ImportacionExcel, EmpleadoBaja,Area, Sobrecarga

# --- 1. Definir el Inline para el Perfil (Pestaña "Perfil") ---
class ProfileInline(StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Perfil'
    # Campos que irán en esta sección/pestaña
    fields = ('phone_number', 'ci', 'image') 

# --- 2. Definir el Admin Personalizado para el Usuario ---
class CustomUserAdmin(BaseUserAdmin):
    # La información de Profile se organiza con Inlines
    inlines = (ProfileInline,)
    
    # La información base de User se organiza con Fieldsets
    # Copiamos y modificamos los fieldsets base del modelo User para crear las pestañas.
    fieldsets = (
        # PESTAÑA 1: Información Personal
        (None, {'fields': ('username', 'password')}), # La primera sección siempre es el nombre principal
        ('Información Personal', {'fields': ('first_name', 'last_name', 'email')}),

        # PESTAÑA 2: Permisos
        ('Permisos y Grupos', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
            'classes': ('collapse',), # Opcional: para esconder la sección por defecto
        }),
        
        # PESTAÑA 3: Fechas Importantes
        ('Fechas Importantes', {
            'fields': ('last_login', 'date_joined'),
            'classes': ('collapse',),
        }),
        # Nota: La pestaña "Perfil" se crea automáticamente por el 'inlines'
    )
    
    # Opcional: Campos a mostrar en la lista del admin
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff')


# --- 3. Registrar el Admin Personalizado ---
# Desregistra el UserAdmin por defecto
admin.site.unregister(User)

# Registra el UserAdmin personalizado con los Fieldsets e Inlines
admin.site.register(User, CustomUserAdmin)

# Función para registrar acciones de usuario en español usando el verbose_name del modelo
def log_user_action(user, action_type, obj):
    ActionLog.objects.create(
        user=user,
        action_type=action_type,
        model_name=obj._meta.verbose_name,  # Usamos el verbose_name del modelo en lugar de model_name
        object_id=obj.pk,
        change_message=f"{action_type} {obj._meta.verbose_name} {obj}",
        timestamp=timezone.now()
    )

# Personalización de AcademicPeriod
class AcademicPeriodAdmin(admin.ModelAdmin):
    list_display = ('name', 'start_date', 'end_date', 'edit_link', 'delete_link')
    search_fields = ('name',)
    list_display_links = ('name',)  # Hacemos que el campo "name" sea el enlace de edición

    def edit_link(self, obj):
        return format_html(
            '<a class="btn btn-warning btn-sm" href="{}" title="Editar"><i class="fas fa-edit"></i></a>',
            f'/admin/app_name/academicperiod/{obj.id}/change/'
        )

    def delete_link(self, obj):
        return format_html(
            '<a class="btn btn-danger btn-sm" href="{}" title="Eliminar"><i class="fas fa-trash-alt"></i></a>',
            f'/admin/app_name/academicperiod/{obj.id}/delete/'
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


@admin.register(ActionLog)
class ActionLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action_type', 'model_name', 'object_id', 'timestamp')
    list_filter = ('action_type', 'model_name', 'timestamp')
    search_fields = ('user__username', 'model_name', 'change_message')

    def has_view_permission(self, request, obj=None):
        # Solo superusuarios pueden ver el registro de acciones
        return request.user.is_superuser

    def has_add_permission(self, request):
        # Deshabilitamos la opción de agregar
        return False

    def has_change_permission(self, request, obj=None):
        # Deshabilitamos la opción de editar
        return False

    def has_delete_permission(self, request, obj=None):
        # Deshabilitamos la opción de eliminar
        return False

    def get_readonly_fields(self, request, obj=None):
        # Todos los campos son de solo lectura
        return [field.name for field in self.model._meta.fields]

    def has_change_permission(self, request, obj=None):
        # Deshabilitamos la opción de editar
        return False

    def has_delete_permission(self, request, obj=None):
        # Deshabilitamos la opción de eliminar
        return False

    def has_add_permission(self, request):
        # Deshabilitamos la opción de agregar
        return False

    def get_history_change_form_template(self, request, object_id=None):
        # Deshabilitamos la vista de historial
        return None
    
    
class CategoriaDocenteFilter(SimpleListFilter):
    title = 'Categoría Docente'  # Título del filtro
    parameter_name = 'categoria_docente'  # Nombre del parámetro utilizado en el filtro

    def lookups(self, request, model_admin):
        """
        Devuelve las opciones que aparecerán en el filtro.
        """
        # Obtener los valores únicos del campo categoria_docente
        categorias = model_admin.model.objects.values_list('categoria_docente', flat=True).distinct()
        
        lookups = []

        # Agregar la opción "Sin categoría" si hay valores vacíos o "nan"
        if any(cat is None or cat == "" or cat == "nan" for cat in categorias):
            lookups.append(('sin_categoria', 'Sin categoría'))

        # Agregar las demás categorías no vacías ni "nan"
        for categoria in categorias:
            if categoria and categoria != "nan":
                lookups.append((categoria, categoria))

        return lookups

    def queryset(self, request, queryset):
        """
        Filtra el conjunto de datos según la opción seleccionada.
        """
        if self.value() == 'sin_categoria':
            # Filtrar por valores vacíos, None, o "nan"
            return queryset.filter(categoria_docente__isnull=True) | queryset.filter(categoria_docente="") | queryset.filter(categoria_docente="nan")
        if self.value():
            # Filtrar por el valor seleccionado
            return queryset.filter(categoria_docente=self.value())

        return queryset

class EmpleadoAdmin(admin.ModelAdmin):
    list_display = ['id_expediente', 'nombre_completo', 'categoria_docente_display']
    list_per_page = 10  # Número de empleados por página
    search_fields = ['nombre', 'apellido_1', 'apellido_2', 'categoria_docente']  # Campos que se pueden buscar
     # Utilizar el filtro personalizado
    list_filter = [CategoriaDocenteFilter, 'nombre']
    def categoria_docente_display(self, obj):
        if not obj.categoria_docente or obj.categoria_docente=="nan" :
            return format_html('<span style="color: red;">Sin categoría</span>')
        return obj.categoria_docente
    categoria_docente_display.admin_order_field = 'categoria_docente'  # Permite ordenar por categoría_docente
    categoria_docente_display.short_description = 'Categoría Docente'  # Título de la columna

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('importar-empleados/', self.admin_site.admin_view(import_employed), name='importar_empleados'),
        ]
        return custom_urls + urls

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        extra_context['importar_excel_url'] = self.get_importar_excel_url()
        
        # Obtener el historial de importaciones
        extra_context['importaciones'] = ImportacionExcel.objects.all()
        
        return super().changelist_view(request, extra_context=extra_context)

    def get_importar_excel_url(self):
        return '/admin/config/empleado/importar-empleados/'  # Ajusta la URL según tu aplicación

    def has_add_permission(self, request):
        return False 
    
    
class EmpleadoBajaAdmin(admin.ModelAdmin):
    list_display = ['id_expediente', 'nombre_completo', 'categoria_docente_display'] 
    
    def categoria_docente_display(self, obj):
        if not obj.categoria_docente or obj.categoria_docente=="nan" :
            return format_html('<span style="color: red;">Sin categoría</span>')
        return obj.categoria_docente
    categoria_docente_display.admin_order_field = 'categoria_docente'  # Permite ordenar por categoría_docente
    categoria_docente_display.short_description = 'Categoría Docente'  


class AreaAdmin(admin.ModelAdmin):
    list_display = ('nombre_area', 'agregar_empleados_button')
    exclude = ('empleados',)  # Excluir el campo 'empleados' del formulario

    def agregar_empleados_button(self, obj):
        # Genera la URL de redirección utilizando reverse, pasando el área ID
        url = reverse('agregar_empleados', args=[obj.pk])  
        return format_html(
            '<a href="{}" class="btn btn-success" title="Agregar Empleados" '
            'data-bs-toggle="tooltip" data-bs-placement="top">'
            '<i class="fas fa-user-plus"></i></a>',
            url
        )

    agregar_empleados_button.short_description = 'Opciones'


    
    
    
            
# Registro de los modelos en el admin
admin.site.register(Area, AreaAdmin)   
admin.site.register(Sobrecarga)   
admin.site.register(ImportacionExcel)
admin.site.register(Empleado, EmpleadoAdmin)
admin.site.register(EmpleadoBaja, EmpleadoBajaAdmin)
admin.site.register(AcademicPeriod, AcademicPeriodAdmin)


