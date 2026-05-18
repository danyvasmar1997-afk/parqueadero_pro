from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
from django.utils import timezone
from django.db import transaction
from .models import Celda, RegistroParqueo
from apps.facturacion.models import Factura, Tarifa
import math

# 1. VISTA PRINCIPAL: PANEL DEL OPERARIO
@login_required(login_url='usuarios:login')
def panel_operario(request):
    if request.method == 'POST':
        placa = request.POST.get('placa', '').strip().upper()
        celda_id = request.POST.get('celda_id')
        
        if placa and celda_id:
            celda = get_object_or_404(Celda, id=celda_id)
            
            if not celda.esta_ocupada:
                # Modifica según tu lógica interna si buscas/creas el vehículo por separado
                # registro = RegistroParqueo.objects.create(placa_vehiculo=placa, celda=celda, fecha_ingreso=timezone.now(), activo=True)
                
                celda.esta_ocupada = True
                celda.save()
                
                hora_str = timezone.now().strftime('%d/%m/%Y %H:%M')
                
                messages.success(
                    request, 
                    f"IMPRIMIR_TICKET,{placa},{celda.codigo},{hora_str}", 
                    extra_tags='imprimir_ingreso'
                )
                messages.success(request, f"Vehículo {placa} ingresado correctamente en la celda {celda.codigo}.")
            else:
                messages.error(request, "La celda seleccionada ya se encuentra ocupada.")
        else:
            messages.error(request, "Todos los campos son obligatorios.")
            
        return redirect('parqueo:panel_operario')

    celdas = Celda.objects.all().order_by('codigo')
    # Ajustado al campo 'activo' que maneja tu signal
    parqueos_activos = RegistroParqueo.objects.filter(activo=True) 
    
    contexto = {
        'celdas': celdas,
        'parqueos_activos': parqueos_activos,
    }
    return render(request, 'parqueo/panel_operario.html', contexto)


# 2. VISTA API: PREVISUALIZAR COBRO (Llamado mediante FETCH de JS)
@login_required(login_url='usuarios:login')
def previsualizar_cobro(request, registro_id):
    registro = get_object_or_404(RegistroParqueo, id=registro_id)
    
    # Simulamos momentáneamente la salida para proyectar los valores exactos del método del modelo
    registro.fecha_salida = timezone.now()
    
    # Creamos una instancia temporal en memoria para usar tu lógica exacta de tarifas sin guardar en DB
    factura_temporal = Factura(registro=registro)
    total_proyectado = factura_temporal.calcular_total()
    
    # Calcular horas a cobrar basándonos en tu regla exacta del modelo para la previsualización del modal
    duracion = registro.fecha_salida - registro.fecha_ingreso
    total_minutos = duracion.total_seconds() / 60
    horas_completas = int(total_minutos // 60)
    minutos_restantes = total_minutos % 60
    
    if horas_completas == 0:
        horas_a_cobrar = 1
    else:
        horas_a_cobrar = horas_completas + 1 if minutos_restantes > 5 else horas_completas

    data = {
        'placa': registro.placa_vehiculo if hasattr(registro, 'placa_vehiculo') else str(registro),
        'celda': registro.celda.codigo,
        'tipo': registro.celda.get_tipo_vehiculo_display(),
        'ingreso': registro.fecha_ingreso.strftime('%d/%m/%Y %I:%M %p'),
        'salida': registro.fecha_salida.strftime('%d/%m/%Y %I:%M %p'),
        'tiempo_minutos': int(total_minutos),
        'horas_cobradas': horas_a_cobrar,
        'total': float(total_proyectado)
    }
    return JsonResponse(data)


# 3. VISTA POST: CONFIRMAR SALIDA Y CREAR FACTURA REAL
@login_required(login_url='usuarios:login')
def registrar_salida(request, registro_id):
    if request.method == 'POST':
        registro = get_object_or_404(RegistroParqueo, id=registro_id)
        metodo_pago = request.POST.get('metodo_pago', 'EFECTIVO')
        
        with transaction.atomic():
            # Establecemos la fecha oficial de salida en el ticket
            registro.fecha_salida = timezone.now()
            registro.save()
            
            # Instanciamos la factura real
            factura = Factura(
                registro=registro,
                metodo_pago=metodo_pago
            )
            # Calculamos el total usando tu regla y lo asignamos antes del guardado
            total = factura.calcular_total()
            factura.total_pagado = total
            factura.save() 
            # El signal 'liberar_celda_y_cerrar_ticket' se encarga de poner activo=False y esta_ocupada=False
        
        messages.success(request, f"Salida confirmada correctamente. Pago registrado en {metodo_pago}.")
        
    return redirect('parqueo:panel_operario')


# 4. VISTA: HISTORIAL Y AUDITORÍA DE CAJA
@login_required(login_url='usuarios:login')
def historial_caja(request):
    hoy = timezone.now().date()
    
    # Traemos las facturas emitidas hoy
    facturas_del_dia = Factura.objects.filter(fecha_pago__date=hoy).order_by('-fecha_pago')
    
    # Calculamos los totales consolidados para las tarjetas superiores (KPIs)
    total_recaudado = sum(f.total_pagado for f in facturas_del_dia)
    total_efectivo = sum(f.total_pagado for f in facturas_del_dia if f.metodo_pago == 'EFECTIVO')
    total_tarjeta = sum(f.total_pagado for f in facturas_del_dia if f.metodo_pago == 'TARJETA')
    total_transferencia = sum(f.total_pagado for f in facturas_del_dia if f.metodo_pago == 'TRANSFERENCIA')
    
    contexto = {
        'facturas_del_dia': facturas_del_dia,
        'total_recaudado': total_recaudado,
        'total_efectivo': total_efectivo,
        'total_tarjeta': total_tarjeta,
        'total_transferencia': total_transferencia,
        'fecha_actual': timezone.now()
    }
    return render(request, 'parqueo/facturas_historial.html', contexto)