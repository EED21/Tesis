from django import forms
from config.models import Area, Empleado, Sobrecarga

class SeleccionarEmpleadoForm(forms.Form):
    def __init__(self, *args, **kwargs):
        area = kwargs.pop('area', None)
        super().__init__(*args, **kwargs)

        # Obtenemos todos los empleados sin área
        self.fields['empleado'] = forms.ModelChoiceField(
            required=True,
            label="Seleccionar Empleado",
            queryset=area.empleados_sin_area.all(),
            widget=forms.Select(attrs={'class': 'form-control select2'})
        )
        
          
         