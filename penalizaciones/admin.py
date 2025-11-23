from django.contrib import admin
from .models import Penalizacion


@admin.register(Penalizacion)
class PenalizacionAdmin(admin.ModelAdmin):
    list_display = ('creada_en', 'usuario', 'tipo', 'reserva')
    list_filter = ('tipo', 'creada_en')
    search_fields = ('usuario__username', 'usuario__first_name', 'usuario__last_name', 'motivo')
