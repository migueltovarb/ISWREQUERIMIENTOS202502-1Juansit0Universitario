"""
Panel de administraci\u00f3n para modelos de autenticac i\u00f3n
"""

from django.contrib import admin
from .models import Rol, PerfilUsuario, SesionAuditoria


@admin.register(Rol)
class RolAdmin(admin.ModelAdmin):
    """
    Administraci\u00f3n de roles del sistema
    """
    list_display = ('nombre', 'descripcion', 'creado_en')
    search_fields = ('nombre', 'descripcion')
    readonly_fields = ('creado_en', 'actualizado_en')


@admin.register(PerfilUsuario)
class PerfilUsuarioAdmin(admin.ModelAdmin):
    """
    Administraci\u00f3n de perfiles de usuario
    """
    list_display = ('user', 'rol', 'correo_institucional', 'codigo_institucional', 'activo', 'bloqueado')
    list_filter = ('rol', 'activo', 'bloqueado', 'creado_en')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'correo_institucional', 'codigo_institucional')
    readonly_fields = ('creado_en', 'actualizado_en', 'fecha_bloqueo')
    fieldsets = (
        ('Informaci\u00f3n de Usuario', {
            'fields': ('user', 'rol')
        }),
        ('Datos Institucionales', {
            'fields': ('correo_institucional', 'codigo_institucional', 'telefono')
        }),
        ('Estado de Cuenta', {
            'fields': ('activo', 'bloqueado', 'fecha_bloqueo', 'motivo_bloqueo')
        }),
        ('Metadatos', {
            'fields': ('creado_en', 'actualizado_en'),
            'classes': ('collapse',)
        }),
    )


@admin.register(SesionAuditoria)
class SesionAuditoriaAdmin(admin.ModelAdmin):
    """
    Auditor\u00eda de sesiones (solo lectura)
    """
    list_display = ('usuario', 'accion', 'exito', 'direccion_ip', 'fecha_hora')
    list_filter = ('accion', 'exito', 'fecha_hora')
    search_fields = ('usuario__username', 'direccion_ip')
    readonly_fields = ('usuario', 'accion', 'direccion_ip', 'user_agent', 'exito', 'mensaje', 'fecha_hora')
    date_hierarchy = 'fecha_hora'
    
    def has_add_permission(self, request):
        """No permitir agregar manualmente"""
        return False
    
    def has_change_permission(self, request, obj=None):
        """Solo lectura"""
        return False
    
    def has_delete_permission(self, request, obj=None):
        """No permitir eliminar"""
        return False
