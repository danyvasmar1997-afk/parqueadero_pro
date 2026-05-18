from django.urls import path
from . import views

app_name = 'parqueo'

urlpatterns = [
    path('', views.panel_operario, name='panel_operario'),
    path('operario/previsualizar/<int:registro_id>/', views.previsualizar_cobro, name='previsualizar_cobro'),
    path('operario/salida/<int:registro_id>/', views.registrar_salida, name='registrar_salida'),
    path('historial-caja/', views.historial_caja, name='historial_caja'),
]