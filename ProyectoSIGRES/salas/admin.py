"""
Admin configuration for Salas app
"""

from django.contrib import admin
from .models import Edificio, TipoSala, Equipamiento, Sala


@admin.register(Edificio)
class EdificioAdmin(admin.ModelAdmin):
    """
    Admin para gestión de edificios
    """
    list_display = ('codigo', 'nombre', 'direccion', 'activo', 'creado_en')
    list_filter = ('activo', 'creado_en')
    search_fields = ('nombre', 'codigo', 'direccion')
    readonly_fields = ('creado_en', 'actualizado_en')
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('codigo', 'nombre')
        }),
        ('Ubicación', {
            'fields': ('direccion', 'descripcion')
        }),
        ('Estado', {
            'fields': ('activo',)
        }),
        ('Metadatos', {
            'fields': ('creado_en', 'actualizado_en'),
            'classes': ('collapse',)
        }),
    )


@admin.register(TipoSala)
class TipoSalaAdmin(admin.ModelAdmin):
    """
    Admin para tipos de sala
    """
    list_display = ('get_nombre_display', 'requiere_autorizacion_especial', 'creado_en')
    list_filter = ('requiere_autorizacion_especial', 'creado_en')
    search_fields = ('nombre', 'descripcion')
    readonly_fields = ('creado_en',)
    
    def get_nombre_display(self, obj):
        return obj.get_nombre_display()
    get_nombre_display.short_description = 'Tipo'


@admin.register(Equipamiento)
class EquipamientoAdmin(admin.ModelAdmin):
    """
    Admin para equipamiento
    """
    list_display = ('nombre', 'activo', 'creado_en')
    list_filter = ('activo', 'creado_en')
    search_fields = ('nombre', 'descripcion')
    readonly_fields = ('creado_en',)


@admin.register(Sala)
class SalaAdmin(admin.ModelAdmin):
    """
    Admin para gestión completa de salas
    """
    list_display = ('codigo', 'nombre', 'edificio', 'tipo', 'capacidad', 'estado', 'activa')
    list_filter = ('edificio', 'tipo', 'estado', 'activa', 'creada_en')
    search_fields = ('nombre', 'codigo', 'descripcion')
    filter_horizontal = ('equipamiento',)
    readonly_fields = ('creada_en', 'actualizada_en')
    
    fieldsets = (
        ('Identificación', {
            'fields': ('codigo', 'nombre', 'edificio', 'piso')
        }),
        ('Características', {
            'fields': ('tipo', 'capacidad', 'equipamiento')
        }),
        ('Estado', {
            'fields': ('estado', 'motivo_estado', 'activa')
        }),
        ('Información Adicional', {
            'fields': ('descripcion', 'imagen', 'notas')
        }),
        ('Control', {
            'fields': ('creada_por',)
        }),
        ('Metadatos', {
            'fields': ('creada_en', 'actualizada_en'),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        """Asignar el usuario que crea la sala"""
        if not change:  # Si es nueva
            obj.creada_por = request.user
        super().save_model(request, obj, form, change)
