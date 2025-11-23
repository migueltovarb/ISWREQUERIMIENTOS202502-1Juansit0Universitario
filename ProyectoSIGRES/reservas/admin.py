"""
Admin configuration for Reservas app
"""

from django.contrib import admin
from .models import Reserva, ReservaMultiple


@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    """
    Admin para gestión de reservas
    """
    list_display = ('codigo_reserva', 'usuario', 'sala', 'fecha', 'hora_inicio', 'hora_fin', 'estado', 'num_personas')
    list_filter = ('estado', 'fecha', 'sala__edificio', 'sala__tipo', 'creada_en')
    search_fields = ('usuario__username', 'usuario__first_name', 'usuario__last_name', 'sala__nombre', 'proposito')
    readonly_fields = ('creada_en', 'actualizada_en', 'confirmada_en', 'cancelada_en', 'duracion_minutos')
    date_hierarchy = 'fecha'
    
    fieldsets = (
        ('Usuario y Sala', {
            'fields': ('usuario', 'sala')
        }),
        ('Fecha y Horario', {
            'fields': ('fecha', 'hora_inicio', 'hora_fin', 'duracion_minutos')
        }),
        ('Detalles de la Reserva', {
            'fields': ('proposito', 'num_personas', 'recursos_solicitados', 'observaciones')
        }),
        ('Estado', {
            'fields': ('estado', 'confirmada_en')
        }),
        ('Cancelación', {
            'fields': ('motivo_cancelacion', 'cancelada_por', 'cancelada_en'),
            'classes': ('collapse',)
        }),
        ('Metadatos', {
            'fields': ('creada_en', 'actualizada_en'),
            'classes': ('collapse',)
        }),
    )
    
    def codigo_reserva(self, obj):
        return f"R-{obj.id:05d}"
    codigo_reserva.short_description = 'Código'
    
    def duracion_minutos(self, obj):
        if not obj:
            return "-"
        try:
            return f"{obj.duracion_minutos()} minutos"
        except Exception:
            return "-"
    duracion_minutos.short_description = 'Duración'
    
    actions = ['confirmar_reservas', 'cancelar_reservas']
    
    def confirmar_reservas(self, request, queryset):
        """Acción para confirmar múltiples reservas"""
        count = 0
        for reserva in queryset.filter(estado='PENDIENTE'):
            reserva.confirmar()
            count += 1
        self.message_user(request, f'{count} reserva(s) confirmada(s).')
    confirmar_reservas.short_description = "Confirmar reservas seleccionadas"
    
    def cancelar_reservas(self, request, queryset):
        """Acción para cancelar múltiples reservas"""
        count = 0
        for reserva in queryset.exclude(estado__in=['CANCELADA', 'COMPLETADA']):
            try:
                reserva.cancelar(request.user, "Cancelada por administrador")
                count += 1
            except:
                pass
        self.message_user(request, f'{count} reserva(s) cancelada(s).')
    cancelar_reservas.short_description = "Cancelar reservas seleccionadas"


@admin.register(ReservaMultiple)
class ReservaMultipleAdmin(admin.ModelAdmin):
    """
    Admin para reservas múltiples
    """
    list_display = ('nombre', 'usuario', 'total_reservas', 'creada_en')
    list_filter = ('creada_en',)
    search_fields = ('nombre', 'descripcion', 'usuario__username')
    filter_horizontal = ('reservas',)
    readonly_fields = ('creada_en', 'total_reservas')
    
    fieldsets = (
        ('Información', {
            'fields': ('usuario', 'nombre', 'descripcion')
        }),
        ('Reservas', {
            'fields': ('reservas', 'total_reservas')
        }),
        ('Metadatos', {
            'fields': ('creada_en',),
            'classes': ('collapse',)
        }),
    )
