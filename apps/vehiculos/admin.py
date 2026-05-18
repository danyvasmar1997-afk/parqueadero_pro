from django.contrib import admin
from .models import Vehiculo

@admin.register(Vehiculo)
class VehiculoAdmin(admin.ModelAdmin):
    list_display = ['placa', 'tipo', 'propietario', 'marca', 'color', 'creado_en']
    search_fields = ['placa', 'propietario__username']
    list_filter = ['tipo']