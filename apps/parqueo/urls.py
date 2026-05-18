from django.urls import path
from apps.parqueo import views  # Importación segura de la app entera

app_name = 'parqueo'

urlpatterns = [
    path('operario/', views.panel_operario, name='panel_operario'),
]