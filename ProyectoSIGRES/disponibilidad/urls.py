"""
URLs para disponibilidad
"""

from django.urls import path
from . import views

app_name = 'disponibilidad'

urlpatterns = [
    path('calendario/', views.calendario_view, name='calendario'),
    path('sala/<int:sala_id>/', views.disponibilidad_sala, name='detalle_sala'),
]
