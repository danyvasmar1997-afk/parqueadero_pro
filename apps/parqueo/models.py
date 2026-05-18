from django.db import models
from apps.vehiculos.models import Vehiculo  # Esta es la única importación externa necesaria
from django.db.models.signals import post_save
from django.dispatch import receiver

class Celda(models.Model):
    TIPOS_VEHICULO = [
        ('CARRO_P', 'Automóvil Pequeño / Compacto'),
        ('CARRO_G', 'Automóvil Grande / Camioneta / SUV'),
        ('MOTO', 'Motocicleta'),
        ('BICI', 'Bicicleta'),
    ]

    codigo = models.CharField(max_length=10, unique=True)
    tipo_vehiculo = models.CharField(max_length=10, choices=TIPOS_VEHICULO, default='CARRO_P')
    esta_ocupada = models.BooleanField(default=False)

    def __str__(self):
        estado = "Ocupada" if self.esta_ocupada else "Disponible"
        return f"Celda {self.codigo} ({self.get_tipo_vehiculo_display()}) - {estado}"


class RegistroParqueo(models.Model):
    vehiculo = models.ForeignKey(Vehiculo, on_delete=models.CASCADE, related_name='registros')
    celda = models.ForeignKey(Celda, on_delete=models.PROTECT, related_name='registros')
    fecha_ingreso = models.DateTimeField(auto_now_add=True)
    fecha_salida = models.DateTimeField(blank=True, null=True)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f"Registro {self.vehiculo.placa} en {self.celda.codigo}"


@receiver(post_save, sender=RegistroParqueo)
def ocupar_celda_al_ingresar(sender, instance, created, **kwargs):
    """ Cuando se crea un ingreso, la celda se marca como ocupada automáticamente """
    if created and instance.activo:
        celda = instance.celda
        celda.esta_ocupada = True
        celda.save()