# config/config/employed/views.py
import pandas as pd
from django.shortcuts import render, redirect
from django.contrib import messages

# Importaciones absolutas
from config.models.empleados import Empleado, EmpleadoBaja
from config.models.areas import Area
from config.models.base import ImportacionExcel
from config.config.employed.forms import ImportarEmpleadosForm


def import_employed(request):
    if request.method == "POST":
        form = ImportarEmpleadosForm(request.POST, request.FILES)
        if form.is_valid():
            excel_file = request.FILES["excel_file"]
            nombre_archivo = excel_file.name

            # Inicializar contadores para las operaciones
            empleados_actualizados = 0
            empleados_agregados = 0
            empleados_restaurados = 0
            empleados_baja = 0

            # Cargar el archivo Excel usando pandas
            try:
                df = pd.read_excel(excel_file, dtype=str)
                df["id_expediente"] = df["id_expediente"].apply(
                    lambda x: str(x).zfill(5)
                )
            except Exception as e:
                messages.error(request, f"Error al leer el archivo: {e}")
                return render(
                    request, "config/employed/importEmployed.html", {"form": form}
                )

            # Obtener todos los IDs de empleados existentes y de bajas en la base de datos
            existing_employees = {
                str(emp.id_expediente): emp for emp in Empleado.objects.all()
            }
            baja_empleados = {
                str(baja.id_expediente) for baja in EmpleadoBaja.objects.all()
            }

            # Procesar cada fila del DataFrame
            for index, row in df.iterrows():
                try:
                    id_expediente = str(row[0])
                    nombre = row[1]
                    apellido_1 = row[2]
                    apellido_2 = row[3] if len(row) > 3 else ""
                    categoria_docente = row[4]
                    area_nombre = row[5]  # Suponiendo que el área está en la columna 6
                    tipo_area = row[
                        6
                    ]  # Suponiendo que el tipo de área está en la columna 7

                    # Validar que los campos obligatorios estén presentes
                    if id_expediente and nombre and apellido_1 and categoria_docente:
                        area = None
                        if tipo_area == "D":
                            # Crear o obtener el área
                            area, created = Area.objects.get_or_create(
                                nombre_area=area_nombre
                            )

                        if id_expediente in existing_employees:
                            empleado = existing_employees[id_expediente]
                            if empleado.categoria_docente != categoria_docente:
                                empleado.categoria_docente = categoria_docente
                                empleado.save()
                                empleados_actualizados += 1
                        elif id_expediente in baja_empleados:
                            empleado_baja = EmpleadoBaja.objects.get(
                                id_expediente=id_expediente
                            )
                            nuevo_empleado = Empleado.objects.create(
                                id_expediente=empleado_baja.id_expediente,
                                nombre=empleado_baja.nombre,
                                apellido_1=empleado_baja.apellido_1,
                                apellido_2=empleado_baja.apellido_2,
                                categoria_docente=categoria_docente,
                            )
                            empleado_baja.delete()
                            empleados_restaurados += 1
                            if area:
                                nuevo_empleado.areas.add(area)

                        else:
                            nuevo_empleado = Empleado.objects.create(
                                id_expediente=id_expediente,
                                nombre=nombre,
                                apellido_1=apellido_1,
                                apellido_2=apellido_2,
                                categoria_docente=categoria_docente,
                            )
                            if area:
                                nuevo_empleado.areas.add(area)
                            empleados_agregados += 1
                    else:
                        messages.error(
                            request, f"Faltan datos en la fila {index + 1}: {row}"
                        )

                except Exception as e:
                    messages.error(
                        request, f"Error procesando la fila {index + 1}: {e}"
                    )

            # Identificar empleados que están de baja
            imported_ids = {str(row[0]) for index, row in df.iterrows()}
            for id_expediente in existing_employees.keys():
                if id_expediente not in imported_ids:
                    empleado = existing_employees[id_expediente]
                    if empleado.id_expediente not in baja_empleados:
                        EmpleadoBaja.objects.create(
                            id_expediente=empleado.id_expediente,
                            nombre=empleado.nombre,
                            apellido_1=empleado.apellido_1,
                            apellido_2=empleado.apellido_2,
                            categoria_docente=empleado.categoria_docente,
                        )
                        empleado.delete()
                        empleados_baja += 1

            # Registrar la importación
            ImportacionExcel.objects.create(
                usuario=request.user, nombre_archivo=nombre_archivo
            )

            # Mostrar resumen de la importación
            messages.success(
                request, f"Archivo {nombre_archivo} importado correctamente."
            )
            messages.info(
                request,
                f"Empleados actualizados: {empleados_actualizados}, "
                f"agregados: {empleados_agregados}, "
                f"restaurados: {empleados_restaurados}, "
                f"movidos a baja: {empleados_baja}.",
            )

            return redirect("employed_list")

    else:
        form = ImportarEmpleadosForm()

    return render(request, "config/employed/importEmployed.html", {"form": form})


def employed_list(request):
    title = "Listado de trabajadores docentes"
    empleados = Empleado.objects.all()

    return render(
        request,
        "config/employed/listEmployed.html",
        {"empleados": empleados, "title": title},
    )


def underpaid_employees_list(request):
    title = "Listado de trabajadores docentes de baja"
    empleados_baja = EmpleadoBaja.objects.all()

    return render(
        request,
        "config/employed/listEmployedUnderpaid.html",
        {"empleados_baja": empleados_baja, "title": title},
    )
