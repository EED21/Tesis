# config/config/area/forms.py
from django import forms
from config.models.empleados import Empleado


class SeleccionarEmpleadoForm(forms.Form):
    def __init__(self, *args, **kwargs):
        area = kwargs.pop("area", None)
        super().__init__(*args, **kwargs)

        if area:
            self.fields["empleado"] = forms.ModelChoiceField(
                required=True,
                label="Seleccionar Empleado",
                queryset=area.empleados_sin_area.all(),
                widget=forms.Select(attrs={"class": "form-control select2"}),
            )
        else:
            self.fields["empleado"] = forms.ModelChoiceField(
                required=True,
                label="Seleccionar Empleado",
                queryset=Empleado.objects.filter(areas=None),
                widget=forms.Select(attrs={"class": "form-control select2"}),
            )
