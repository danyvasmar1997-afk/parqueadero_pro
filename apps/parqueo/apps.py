from django.apps import AppConfig

class ParqueoConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.parqueo'

    def ready(self):
        pass  # Limpio, sin imports que causen bucles