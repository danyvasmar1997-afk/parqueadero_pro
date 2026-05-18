from django.contrib import admin
from .models import Tarifa, Factura

@admin.register(Tarifa)
class TarifaAdmin(admin.ModelAdmin):
    list_display = ['tipo_vehiculo', 'valor_hora', 'valor_dia', 'valor_mes']

@admin.register(Factura)
class FacturaAdmin(admin.ModelAdmin):
    list_display = ['id', 'get_placa', 'total_pagado', 'fecha_pago', 'metodo_pago']
    list_filter = ['metodo_pago', 'fecha_pago']
    
    # Truco para mostrar la placa del vehiculo en la lista de facturas
    def get_placa(self, obj):
        return obj.registro.vehiculo.placa
    get_placa.short_description = 'Placa'