# config/config/area/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.template.loader import render_to_string
from xhtml2pdf import pisa
from django.core.paginator import Paginator
from django.utils import timezone
from django.db.models import Count
from django.db.models.functions import TruncMonth
from datetime import datetime

# Importaciones absolutas
from config.models.areas import Area, Sobrecarga
from config.models.empleados import Empleado
from config.config.area.forms import SeleccionarEmpleadoForm


def addEmployedArea(request, area_id):
    area = get_object_or_404(Area, pk=area_id)

    if request.method == "POST":
        form = SeleccionarEmpleadoForm(request.POST, area=area)
        if form.is_valid():
            empleado_seleccionado = form.cleaned_data["empleado"]
            area.empleados.add(empleado_seleccionado)
            return redirect("addEmployedArea", area_id=area_id)
    else:
        form = SeleccionarEmpleadoForm(area=area)

    empleados = area.empleados.all()

    paginator = Paginator(empleados, 10)
    page_number = request.GET.get("page")
    empleados_paginated = paginator.get_page(page_number)

    return render(
        request,
        "config/area/addEmployedArea.html",
        {"form": form, "area": area, "empleados": empleados_paginated},
    )


def delete_employed(request, area_id, empleado_id):
    area = get_object_or_404(Area, pk=area_id)
    empleado = get_object_or_404(Empleado, pk=empleado_id)

    if request.method == "POST":
        area.empleados.remove(empleado)
        return redirect("addEmployedArea", area_id=area.id)

    return redirect("addEmployedArea", area_id=area.id)


def area_list(request):
    title = "Listado de Áreas"
    areas = Area.objects.all()
    return render(
        request, "config/area/listArea.html", {"areas": areas, "title": title}
    )


def add_sobrecarga(request, area_id):
    title = "Registrar sobrecarga docente para"
    area = get_object_or_404(Area, id=area_id)
    empleados = area.empleados.all()
    actividades = range(1, 15)

    if request.method == "POST":
        for empleado in empleados:
            total_horas = 0
            actividad_horas = {}

            for i in actividades:
                field_name = f"actividades_{empleado.id}_{i}"
                horas = int(request.POST.get(field_name, 0))
                actividad_horas[f"actividad_{i}"] = horas
                total_horas += horas

            horas_sobrecarga = max(total_horas - 114, 0)
            horas_sobrecarga_limitadas = min(horas_sobrecarga, 190.6)

            current_month = timezone.now().month
            current_year = timezone.now().year

            if not Sobrecarga.objects.filter(
                empleado=empleado,
                area=area,
                fecha__month=current_month,
                fecha__year=current_year,
            ).exists():
                Sobrecarga.objects.create(
                    area=area,
                    empleado=empleado,
                    **actividad_horas,
                    total_horas_trabajadas=total_horas,
                    horas_sobrecarga=horas_sobrecarga_limitadas,
                    fecha=timezone.now(),
                )

        return redirect("list_sobrecarga", area_id=area.id)

    return render(
        request,
        "config/area/add_sobrecarga.html",
        {
            "area": area,
            "empleados": empleados,
            "actividades": actividades,
            "title": title,
        },
    )


def edit_sobrecarga(request, area_id):
    title = "Editar sobrecarga docente para"
    area = get_object_or_404(Area, id=area_id)
    year = request.GET.get("year")
    month = request.GET.get("month")

    if not year or not month:
        return redirect("list_sobrecarga", area_id=area.id)

    try:
        year = int(year)
        month = int(month)
        if month < 1 or month > 12:
            return redirect("list_sobrecarga", area_id=area.id)
    except ValueError:
        return redirect("list_sobrecarga", area_id=area.id)

    empleados_sobrecarga = Sobrecarga.objects.filter(
        area_id=area_id, fecha__year=year, fecha__month=month
    )

    if not empleados_sobrecarga.exists():
        return redirect("list_sobrecarga", area_id=area.id)

    actividades = range(1, 15)
    actividades_data = {}

    for empleado in empleados_sobrecarga:
        actividades_data[empleado.empleado.id] = {
            i: getattr(empleado, f"actividad_{i}", 0) for i in actividades
        }

    if request.method == "POST":
        for empleado in empleados_sobrecarga:
            total_horas = sum(
                int(request.POST.get(f"actividades_{empleado.empleado.id}_{i}", 0))
                for i in actividades
            )

            horas_sobrecarga = max(total_horas - 114, 0)
            horas_sobrecarga_limitadas = min(horas_sobrecarga, 190.6)

            empleado.total_horas_trabajadas = total_horas
            empleado.horas_sobrecarga = horas_sobrecarga_limitadas

            for i in actividades:
                actividad_horas = int(
                    request.POST.get(f"actividades_{empleado.empleado.id}_{i}", 0)
                )
                setattr(empleado, f"actividad_{i}", actividad_horas)

            empleado.save()

        return redirect("list_sobrecarga", area_id=area.id)

    return render(
        request,
        "config/area/edit_sobrecarga.html",
        {
            "area": area,
            "empleados_sobrecarga": empleados_sobrecarga,
            "actividades": actividades,
            "actividades_data": actividades_data,
            "year": year,
            "month": month,
            "title": title,
        },
    )


def list_sobrecarga(request, area_id):
    title = "Lista de Sobrecargas para el Área"
    area = get_object_or_404(Area, id=area_id)
    current_year = datetime.now().year
    current_month = datetime.now().month

    sobrecargas = (
        Sobrecarga.objects.filter(area_id=area_id)
        .annotate(month=TruncMonth("fecha"))
        .values("month")
        .annotate(total=Count("id"))
        .order_by("-month")
    )

    month_names = [
        "",
        "Enero",
        "Febrero",
        "Marzo",
        "Abril",
        "Mayo",
        "Junio",
        "Julio",
        "Agosto",
        "Septiembre",
        "Octubre",
        "Noviembre",
        "Diciembre",
    ]

    for sobrecarga in sobrecargas:
        month = sobrecarga["month"].month
        year = sobrecarga["month"].year
        sobrecarga["year"] = year
        sobrecarga["month"] = month
        sobrecarga["month_year"] = f"{month_names[month]} - {year}"

    existe_sobrecarga = any(
        sobrecarga["year"] == current_year and sobrecarga["month"] == current_month
        for sobrecarga in sobrecargas
    )

    context = {
        "area": area,
        "sobrecargas": sobrecargas,
        "existe_sobrecarga": existe_sobrecarga,
        "title": title,
    }

    return render(request, "config/area/list_sobrecarga.html", context)


def detail_sobrecarga_month(request, area_id):
    area = get_object_or_404(Area, id=area_id)
    year = request.GET.get("year")
    month = request.GET.get("month")

    if not year or not month:
        return redirect("list_sobrecarga", area_id=area.id)

    try:
        year = int(year)
        month = int(month)
        if month < 1 or month > 12:
            return redirect("list_sobrecarga", area_id=area.id)
    except ValueError:
        return redirect("list_sobrecarga", area_id=area.id)

    empleados_sobrecarga = Sobrecarga.objects.filter(
        area_id=area_id, fecha__year=year, fecha__month=month
    )

    if not empleados_sobrecarga.exists():
        return redirect("list_sobrecarga", area_id=area.id)

    context = {
        "area": area,
        "empleados_sobrecarga": empleados_sobrecarga,
        "year": year,
        "month": month,
    }

    return render(request, "config/area/detail_sobrecarga_month.html", context)


def generar_pdf_sobrecarga_month(request, area_id):
    area = get_object_or_404(Area, id=area_id)
    year = request.GET.get("year")
    month = request.GET.get("month")

    if not year or not month:
        return HttpResponse("Año y mes son requeridos.", status=400)

    try:
        year = int(year)
        month = int(month)
        if month < 1 or month > 12:
            return HttpResponse("Mes inválido.", status=400)
    except ValueError:
        return HttpResponse("Año y mes deben ser números.", status=400)

    empleados_sobrecarga = Sobrecarga.objects.filter(
        area_id=area_id, fecha__year=year, fecha__month=month
    )

    if not empleados_sobrecarga.exists():
        return HttpResponse(
            "No hay registros para el mes y año especificados.", status=404
        )

    context = {
        "empleados_sobrecarga": empleados_sobrecarga,
        "year": year,
        "month": month,
        "area": area,
        "max_actividades": 14,
    }
    html_string = render_to_string("config/area/report_sobrecarga.html", context)

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = (
        f'attachment; filename="reporte_sobrecarga_{area}_{year}_{month}.pdf"'
    )

    pisa_status = pisa.CreatePDF(
        html_string, dest=response, encoding="UTF-8", show_error_as_pdf=True
    )

    if pisa_status.err:
        return HttpResponse("Error al generar PDF", status=500)

    return response
