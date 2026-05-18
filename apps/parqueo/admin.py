from django.contrib import admin
from apps.parqueo.models import Celda, RegistroParqueo  # Importación absoluta

@admin.register(Celda)
class CeldaAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'tipo_vehiculo', 'esta_ocupada')
    list_filter = ('tipo_vehiculo', 'esta_ocupada')
    search_fields = ('codigo',)

@admin.register(RegistroParqueo)
class RegistroParqueoAdmin(admin.ModelAdmin):
    list_display = ('vehiculo', 'celda', 'fecha_ingreso', 'fecha_salida', 'activo')
    list_filter = ('activo', 'fecha_ingreso')
    search_fields = ('vehiculo__placa', 'celda__codigo')