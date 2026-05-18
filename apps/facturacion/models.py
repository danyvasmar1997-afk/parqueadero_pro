from django.db import models
from apps.parqueo.models import RegistroParqueo
import math
from django.db.models.signals import post_save
from django.dispatch import receiver


class Tarifa(models.Model):
    TIPOS_VEHICULO = [
        ('CARRO_P', 'Automóvil Pequeño / Compacto'),
        ('CARRO_G', 'Automóvil Grande / Camioneta / SUV'),
        ('MOTO', 'Motocicleta'),
        ('BICI', 'Bicicleta'),
    ]

    tipo_vehiculo = models.CharField(max_length=10, choices=TIPOS_VEHICULO, unique=True)
    valor_hora = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    valor_dia = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    valor_mes = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)

    def __str__(self):
        return f"Tarifas para {self.get_tipo_vehiculo_display()}"


class Factura(models.Model):
    registro = models.OneToOneField(RegistroParqueo, on_delete=models.CASCADE, related_name='factura')
    total_pagado = models.DecimalField(max_digits=10, decimal_places=2, editable=False, default=0.00)
    fecha_pago = models.DateTimeField(auto_now_add=True)
    metodo_pago = models.CharField(
        max_length=20, 
        choices=[('EFECTIVO', 'Efectivo'), ('TARJETA', 'Tarjeta'), ('TRANSFERENCIA', 'Transferencia')],
        default='EFECTIVO'
    )

    def calcular_total(self):
        """ menos de 60 min paga 1 hora. 
            Pasados 5 min de la hora, cobra la siguiente completa. """
        if not self.registro.fecha_salida:
            return 0.00  # El carro no ha salido, no se puede calcular

        # 1. Calcular el tiempo total que estuvo parqueado
        duracion = self.registro.fecha_salida - self.registro.fecha_ingreso
        total_minutos = duracion.total_seconds() / 60

        # 2. Buscar la tarifa asignada a este tipo de vehículo
        tipo_v = self.registro.vehiculo.tipo
        try:
            tarifa = Tarifa.objects.get(tipo_vehiculo=tipo_v)
            precio_hora = float(tarifa.valor_hora)
        except Tarifa.DoesNotExist:
            precio_hora = 0.00  # Si no hay tarifa configurada

        # 3. Aplicar tus reglas exactas de tiempo
        horas_completas = int(total_minutos // 60)
        minutos_restantes = total_minutos % 60

        if horas_completas == 0:
            horas_a_cobrar = 1
        else:
            if minutos_restantes > 5:
                horas_a_cobrar = horas_completas + 1
            else:
                horas_a_cobrar = horas_completas

        return horas_a_cobrar * precio_hora

    def save(self, *args, **kwargs):
        self.total_pagado = self.calcular_total()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Factura #{self.id} - {self.registro.vehiculo.placa} - Total: ${self.total_pagado}"



@receiver(post_save, sender=Factura)
def liberar_celda_y_cerrar_ticket(sender, instance, created, **kwargs):
    """ Cuando se genera la factura, se libera la celda y el ticket pasa a estar inactivo """
    if created:
        registro = instance.registro
        
        registro.activo = False
        registro.save()
        
        celda = registro.celda
        celda.esta_ocupada = False
        celda.save()