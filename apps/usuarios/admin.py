from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario

class PersonalizadoUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Información de Parqueadero', {'fields': ('rol', 'telefono')}),
    )
    list_display = ['username', 'email', 'rol', 'telefono', 'is_staff']
    list_filter = ['rol', 'is_staff']

admin.site.register(Usuario, PersonalizadoUserAdmin)