"""
URLs para reservas
"""

from django.urls import path
from . import views

app_name = 'reservas'

urlpatterns = [
    path('mis-reservas/', views.mis_reservas, name='mis_reservas'),
    path('crear/', views.crear_reserva, name='crear'),
    path('cancelar/<int:reserva_id>/', views.cancelar_reserva, name='cancelar'),
]
