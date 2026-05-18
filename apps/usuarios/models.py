from django.db import models
from django.contrib.auth.models import AbstractUser

class Usuario(AbstractUser):
    # Definir los roles de usuario 
    ROLES = [
        ('ADMIN', 'Administrador'),
        ('OPERARIO', 'Operario de Patio'),
        ('CLIENTE', 'Cliente/Conductor'),
    ]
    
    rol = models.CharField(
        max_length=15, 
        choices=ROLES, 
        default='OPERARIO'
    )
    
    telefono = models.CharField(
        max_length=20, 
        blank=True, 
        null=True
    )

    def __str__(self):
        return f"{self.username} - {self.get_rol_display()}"