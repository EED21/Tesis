from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.template.loader import render_to_string
from xhtml2pdf import pisa
from django.core.paginator import Paginator
from config.models import Area, Empleado, Sobrecarga
from datetime import datetime
from django.utils import timezone
from django.db.models import Count
from django.db.models.functions import TruncMonth


from .forms import SeleccionarEmpleadoForm  # Asegúrate de crear este formulario


def addEmployedArea(request, area_id):
    area = get_object_or_404(Area, pk=area_id)

    if request.method == 'POST':
        form = SeleccionarEmpleadoForm(request.POST, area=area)
        if form.is_valid():
            empleado_seleccionado = form.cleaned_data['empleado']
            area.empleados.add(empleado_seleccionado)
            return redirect('addEmployedArea', area_id=area_id)
    else:
        form = SeleccionarEmpleadoForm(area=area)

    empleados = area.empleados.all()

    paginator = Paginator(empleados, 10)
    page_number = request.GET.get('page')
    empleados_paginated = paginator.get_page(page_number)

    return render(request, 'config/addEmployedArea.html', {
        'form': form,
        'area': area,
        'empleados': empleados_paginated
    })

def delete_employed(request, area_id, empleado_id):
    area = get_object_or_404(Area, pk=area_id)  # Get the area
    empleado = get_object_or_404(Empleado, pk=empleado_id)  # Get the employee

    if request.method == 'POST':
        area.empleados.remove(empleado)  # Remove the employee from the area
        return redirect('addEmployedArea', area_id=area.id)  # Redirect back to the area page

    return redirect('addEmployedArea', area_id=area.id)  # Fallback redirect
   
def area_list(request):
    title='Listado de Áreas'
    areas = Area.objects.all()
    return render(request,'config/listArea.html',{"areas":areas,"title":title})

def add_sobrecarga(request, area_id):
    title= 'Registrar sobrecarga docente para'

    area = get_object_or_404(Area, id=area_id)
    empleados = area.empleados.all()  # Todos los empleados del área
    actividades = range(1, 15)  # Actividades 1-14

    if request.method == 'POST':
        for empleado in empleados:
            total_horas = 0
            actividad_horas = {}

            # Recoger las horas trabajadas en cada actividad
            for i in actividades:
                field_name = f'actividades_{empleado.id}_{i}'
                horas = int(request.POST.get(field_name, 0))  # Obtener horas de la actividad i
                actividad_horas[f'actividad_{i}'] = horas
                total_horas += horas

            # Calcular horas de sobrecarga (THP: Total Horas Permitidas es 114)
            horas_sobrecarga = max(total_horas - 114, 0)
            horas_sobrecarga_limitadas = min(horas_sobrecarga, 190.6)

            # Obtener el mes y el año actuales
            current_month = timezone.now().month
            current_year = timezone.now().year

            # Comprobar si ya existe un registro para este empleado en el mes actual
            if not Sobrecarga.objects.filter(
                empleado=empleado,
                area=area,
                fecha__month=current_month,
                fecha__year=current_year
            ).exists():
                # Guardar la sobrecarga del empleado
                Sobrecarga.objects.create(
                    area=area,
                    empleado=empleado,
                    **actividad_horas,  # Asignar todas las actividades dinámicamente
                    total_horas_trabajadas=total_horas,
                    horas_sobrecarga=horas_sobrecarga_limitadas,
                    fecha=timezone.now()  # Asegúrate de tener un campo 'fecha' en tu modelo
                )

        return redirect('list_sobrecarga', area_id=area.id)  # Redirigir después de guardar

    return render(request, 'config/add_sobrecarga.html', {
        'area': area,
        'empleados': empleados,
        'actividades': actividades,
        'title': title
    })

def edit_sobrecarga(request, area_id):
    title= 'Editar sobrecarga docente para'
    area = get_object_or_404(Area, id=area_id)
    year = request.GET.get('year')
    month = request.GET.get('month')

    if not year or not month:
        return redirect('list_sobrecarga', area_id=area.id)

    try:
        year = int(year)
        month = int(month)
        if month < 1 or month > 12:
            return redirect('list_sobrecarga', area_id=area.id)
    except ValueError:
        return redirect('list_sobrecarga', area_id=area.id)

    empleados_sobrecarga = Sobrecarga.objects.filter(
        area_id=area_id,
        fecha__year=year,
        fecha__month=month
    )

    if not empleados_sobrecarga.exists():
        return redirect('list_sobrecarga', area_id=area.id)

    actividades = range(1, 15)  # Actividades 1-14

    # Crear un diccionario con los valores de las actividades para cada empleado
    actividades_data = {}

    for empleado in empleados_sobrecarga:
        actividades_data[empleado.empleado.id] = {
            i: getattr(empleado, f'actividad_{i}', 0) for i in actividades
        }

    if request.method == 'POST':
        for empleado in empleados_sobrecarga:
            total_horas = sum(int(request.POST.get(f'actividades_{empleado.empleado.id}_{i}', 0)) for i in actividades)
            
            # Calcular horas de sobrecarga
            horas_sobrecarga = max(total_horas - 114, 0)
            horas_sobrecarga_limitadas = min(horas_sobrecarga, 190.6)

            # Actualizar el registro de sobrecarga
            empleado.total_horas_trabajadas = total_horas
            empleado.horas_sobrecarga = horas_sobrecarga_limitadas


            # Guardar las horas de cada actividad
            for i in actividades:
                actividad_horas = int(request.POST.get(f'actividades_{empleado.empleado.id}_{i}', 0))
                setattr(empleado, f'actividad_{i}', actividad_horas)

            empleado.save()

        return redirect('list_sobrecarga', area_id=area.id)

    # Cargar los valores actuales para el formulario
    return render(request, 'config/edit_sobrecarga.html', {
        'area': area,
        'empleados_sobrecarga': empleados_sobrecarga,
        'actividades': actividades,
        'actividades_data': actividades_data,
        'year': year,
        'month': month,
        'title':title
    })

def list_sobrecarga(request, area_id):
    title='Lista de Sobrecargas para el Área'
    area = get_object_or_404(Area, id=area_id)
    current_year = datetime.now().year
    current_month = datetime.now().month

    # Recuperar sobrecargas agrupadas por mes y año
    sobrecargas = (
        Sobrecarga.objects.filter(area_id=area_id)
        .annotate(month=TruncMonth('fecha'))  # Agrupar por mes
        .values('month')
        .annotate(total=Count('id'))
        .order_by('-month')
    )

    # Agregar el año, el mes y el formato "MM - YYYY" a cada sobrecarga
    month_names = [
        "", "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
        "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"
    ]
    
    for sobrecarga in sobrecargas:
        month = sobrecarga['month'].month
        year = sobrecarga['month'].year
        sobrecarga['year'] = year
        sobrecarga['month'] = month
        sobrecarga['month_year'] = f"{month_names[month]} - {year}"  # Formato "MM - YYYY"

    # Verificar si hay una sobrecarga existente para el mes actual
    existe_sobrecarga = any(
        sobrecarga['year'] == current_year and sobrecarga['month'] == current_month
        for sobrecarga in sobrecargas
    )

    context = {
        'area': area,
        'sobrecargas': sobrecargas,
        'existe_sobrecarga': existe_sobrecarga,  # Pasar esto a la plantilla
        'title': title,
    }

    return render(request, 'config/list_sobrecarga.html', context)

def detail_sobrecarga_month(request, area_id):
    # Obtener el área por ID
    area = get_object_or_404(Area, id=area_id)

    # Obtener el año y mes de la fecha actual
    year = request.GET.get('year')
    month = request.GET.get('month')

    # Verifica que year y month sean válidos
    if not year or not month:
        return redirect('list_sobrecarga', area_id=area.id)

    try:
        year = int(year)
        month = int(month)
        
        # Validar que el mes esté en el rango correcto
        if month < 1 or month > 12:
            return redirect('list_sobrecarga', area_id=area.id)
    except ValueError:
        return redirect('list_sobrecarga', area_id=area.id)

    # Filtrar las sobrecargas de esa área y mes específico
    empleados_sobrecarga = Sobrecarga.objects.filter(
        area_id=area_id, 
        fecha__year=year, 
        fecha__month=month
    )

    # Verificar si no hay registros para el mes y año especificados
    if not empleados_sobrecarga.exists():
        # Puedes redirigir o mostrar un mensaje
        return redirect('list_sobrecarga', area_id=area.id)

    # Pasar los datos al template
    context = {
        'area': area,
        'empleados_sobrecarga': empleados_sobrecarga,
        'year': year,
        'month': month,
    }
    
    return render(request, 'config/detail_sobrecarga_month.html', context)



def generar_pdf_sobrecarga_month(request, area_id):
    # Obtener el área por ID
    area = get_object_or_404(Area, id=area_id)

    # Obtener el año y mes de la solicitud
    year = request.GET.get('year')
    month = request.GET.get('month')

    # Validaciones
    if not year or not month:
        return HttpResponse("Año y mes son requeridos.", status=400)

    try:
        year = int(year)
        month = int(month)
        if month < 1 or month > 12:
            return HttpResponse("Mes inválido.", status=400)
    except ValueError:
        return HttpResponse("Año y mes deben ser números.", status=400)

    # Filtrar las sobrecargas
    empleados_sobrecarga = Sobrecarga.objects.filter(
        area_id=area_id, 
        fecha__year=year, 
        fecha__month=month
    )

    if not empleados_sobrecarga.exists():
        return HttpResponse("No hay registros para el mes y año especificados.", status=404)

    # Crear el contenido HTML
    context = {
        'empleados_sobrecarga': empleados_sobrecarga,
        'year': year,
        'month': month,
        'area': area,
        'max_actividades': 14
    }
    html_string = render_to_string('config/report_sobrecarga.html', context)

    # Generar el PDF en orientación horizontal
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="reporte_sobrecarga_{area}_{year}_{month}.pdf"'

    # Convertir HTML a PDF
    pisa_status = pisa.CreatePDF(
        html_string, 
        dest=response, 
        encoding='UTF-8', 
        show_error_as_pdf=True
    )

    if pisa_status.err:
        return HttpResponse('Error al generar PDF', status=500)

    return response
