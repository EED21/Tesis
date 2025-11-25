# config/admin.py
from django.contrib import admin
from django.contrib.auth.models import User

# Importar todos los modelos
from config.models.base import ImportacionExcel, ActionLog
from config.models.empleados import (
    Empleado,
    EmpleadoDocente,
    EmpleadoNoDocente,
    EmpleadoBaja,
)
from config.models.areas import Area, Sobrecarga
from config.models.academicos import AcademicPeriod
from config.models.users import Profile

# Importar todos los admins personalizados
from config.admin.users import CustomUserAdmin, ProfileAdmin
from config.admin.empleados import (
    EmpleadoAdmin,
    EmpleadoBajaAdmin,
    EmpleadoDocenteAdmin,
    EmpleadoNoDocenteAdmin,
)
from config.admin.areas import AreaAdmin, SobrecargaAdmin
from config.admin.academicos import AcademicPeriodAdmin

# Desregistrar User por defecto y registrar personalizado
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

# Registrar modelos con sus admins personalizados
print("Esta en el admins ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++")
admin.site.register(Empleado, EmpleadoAdmin)
admin.site.register(EmpleadoDocente, EmpleadoDocenteAdmin)
admin.site.register(EmpleadoNoDocente, EmpleadoNoDocenteAdmin)
admin.site.register(EmpleadoBaja, EmpleadoBajaAdmin)
admin.site.register(Area, AreaAdmin)
admin.site.register(Sobrecarga, SobrecargaAdmin)
admin.site.register(AcademicPeriod, AcademicPeriodAdmin)
admin.site.register(Profile, ProfileAdmin)

# Modelos sin admin personalizado (si los quieres en el admin)
admin.site.register(ImportacionExcel)
admin.site.register(ActionLog)
