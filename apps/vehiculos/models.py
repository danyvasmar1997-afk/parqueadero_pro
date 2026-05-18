from django.db import models
from django.conf import settings

class Vehiculo(models.Model):
    TIPOS_VEHICULO = [
        ('CARRO_P', 'Automóvil Pequeño / Compacto'),
        ('CARRO_G', 'Automóvil Grande / Camioneta / SUV'),
        ('MOTO', 'Motocicleta'),
        ('BICI', 'Bicicleta'),
    ]
    propietario = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='vehiculos',
        blank=True, 
        null=True
    )
    
    placa = models.CharField(max_length=10, unique=True)
    tipo = models.CharField(max_length=10, choices=TIPOS_VEHICULO, default='CARRO')
    marca = models.CharField(max_length=50, blank=True, null=True)
    modelo = models.CharField(max_length=50, blank=True, null=True)
    color = models.CharField(max_length=20, blank=True, null=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.placa} - {self.get_tipo_display()}"