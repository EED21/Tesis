# config/admin/__init__.py
from config.admin.users import CustomUserAdmin, ProfileAdmin
from config.admin.empleados import EmpleadoAdmin, EmpleadoBajaAdmin, EmpleadoDocenteAdmin, EmpleadoNoDocenteAdmin
from config.admin.areas import AreaAdmin, SobrecargaAdmin
from config.admin.academicos import AcademicPeriodAdmin

__all__ = [
    'CustomUserAdmin',
    'ProfileAdmin',
    'EmpleadoAdmin',
    'EmpleadoBajaAdmin', 
    'EmpleadoDocenteAdmin',
    'EmpleadoNoDocenteAdmin',
    'AreaAdmin',
    'SobrecargaAdmin',
    'AcademicPeriodAdmin',
]