from django.apps import AppConfig

class FacturacionConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.facturacion'

    def ready(self):
        # Este método le dice a Django: "Apenas prendas, conéctate a las señales"
        import apps.facturacion.models