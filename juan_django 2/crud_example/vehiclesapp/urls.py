from django.urls import path
from .views import create_view

urlpatterns = [
    path("crear/", create_view, name="vehiculo_create"),
]
