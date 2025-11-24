
from django.template.defaulttags import register


@register.filter
def get_activity_value(sobrecarga, empleado_id, actividad_num):
    """Returns the value of the activity corresponding to an employee in a surcharge."""
    if sobrecarga.empleado.id == empleado_id:
        return getattr(sobrecarga, f"actividad_{actividad_num}", 0)
    return 0


@register.filter
def get_item(dictionary, key):
    return dictionary.get(key)
