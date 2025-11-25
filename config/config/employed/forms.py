# config/config/employed/forms.py
from django import forms


class ImportarEmpleadosForm(forms.Form):
    excel_file = forms.FileField(
        label="Archivo Excel",
        help_text="Seleccione un archivo Excel (.xlsx, .xls) con los datos de los empleados",
        widget=forms.FileInput(
            attrs={"class": "form-control", "accept": ".xlsx, .xls"}
        ),
    )

    def clean_excel_file(self):
        excel_file = self.cleaned_data.get("excel_file")

        if not excel_file:
            raise forms.ValidationError("Debe seleccionar un archivo Excel")

        allowed_extensions = [".xlsx", ".xls"]
        file_extension = excel_file.name.lower()

        if not any(file_extension.endswith(ext) for ext in allowed_extensions):
            raise forms.ValidationError(
                "Formato de archivo no válido. Solo se permiten archivos Excel (.xlsx, .xls)"
            )

        max_size = 10 * 1024 * 1024
        if excel_file.size > max_size:
            raise forms.ValidationError(
                "El archivo es demasiado grande. Tamaño máximo: 10MB"
            )

        return excel_file
