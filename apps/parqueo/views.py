from django.shortcuts import render, redirect
from django.contrib import messages
from apps.parqueo.models import Celda, RegistroParqueo  # Importación absoluta
from apps.vehiculos.models import Vehiculo

def panel_operario(request):
    if request.method == 'POST':
        placa_ingresada = request.POST.get('placa', '').strip().upper()
        celda_id = request.POST.get('celda_id')
        
        if placa_ingresada and celda_id:
            try:
                # 1. Obtener la celda
                celda = Celda.objects.get(id=celda_id)
                
                if celda.esta_ocupada:
                    messages.error(request, f"⚠️ La celda {celda.codigo} ya está ocupada.")
                    return redirect('parqueo:panel_operario')

                # 2. Buscar o crear el vehículo solo con la placa
                vehiculo, creado = Vehiculo.objects.get_or_create(placa=placa_ingresada)
                
                # 3. Crear el registro (la señal post_save en tus models se encargará del resto)
                RegistroParqueo.objects.create(
                    vehiculo=vehiculo,
                    celda=celda,
                    activo=True
                )
                
                messages.success(request, f"🚀 ¡Ingreso Exitoso! Vehículo {placa_ingresada} en Celda {celda.codigo}.")
                
            except Exception as e:
                messages.error(request, f"Error al procesar el ingreso: {str(e)}")
                
        return redirect('parqueo:panel_operario')

    # --- GET: Cargar el Dashboard ---
    celdas = Celda.objects.all().order_by('codigo')
    parqueos_activos = RegistroParqueo.objects.filter(activo=True).order_by('-fecha_ingreso')
    
    contexto = {
        'celdas': celdas,
        'parqueos_activos': parqueos_activos,
    }
    return render(request, 'parqueo/panel_operario.html', contexto)