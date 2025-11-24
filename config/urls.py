from django.urls import path

from config.config.employed.views import (
    import_employed,
    employed_list,
    underpaid_employees_list,
)
from config.config.area.views import (
    addEmployedArea,
    area_list,
    delete_employed,
    add_sobrecarga,
    list_sobrecarga,
    edit_sobrecarga,
    detail_sobrecarga_month,
    generar_pdf_sobrecarga_month,
)
from config.views import home
from django.contrib.auth.decorators import login_required


urlpatterns = [
    # Home
    path("", login_required(home), name="home"),
    # Employed
    path("import-employed/", login_required(import_employed), name="import_employed"),
    path("list-employed/", login_required(employed_list), name="employed_list"),
    path(
        "list-employed-underpaid/",
        login_required(underpaid_employees_list),
        name="underpaid_employees_list",
    ),
    # Area
    path("list-area/", login_required(area_list), name="area_list"),
    path("add-employed-area/<int:area_id>/", login_required(addEmployedArea), name="addEmployedArea"),
    path(
        "delete-employee/<int:area_id>/<int:empleado_id>/",
        login_required(delete_employed),
        name="deleteEmployed",
    ),
    # Sobrecarga
    path("area/<int:area_id>/add_sobrecarga/", login_required(add_sobrecarga), name="add_sobrecarga"),
    path(
        "area/<int:area_id>/list_sobrecarga/", login_required(list_sobrecarga), name="list_sobrecarga"
    ),
    path(
        "area/<int:area_id>/sobrecarga/edit/", login_required(edit_sobrecarga), name="edit_sobrecarga"
    ),
    path(
        "area/<int:area_id>/sobrecarga/",
        login_required(detail_sobrecarga_month),
        name="detail_sobrecarga_month",
    ),
    path(
        "reporte_sobrecarga/<int:area_id>/",
        login_required(generar_pdf_sobrecarga_month),
        name="reporte_sobrecarga",
    ),
]
