from django import forms
from .models import vehiculo

class VehiculoForm(forms.ModelForm):
    class Meta:
        model = vehiculo
        fields = ["placa", "marca", "color", "modelo"]
        labels = {
            "placa": "Número de placa",
            "marca": "Marca del vehículo",
            "color": "Color del vehículo",
            "modelo": "Modelo del vehículo",
        }
        widgets = {
            "placa": forms.TextInput(attrs={"class": "form-control"}),
            "marca": forms.TextInput(attrs={"class": "form-control"}),
            "color": forms.Select(attrs={"class": "form-control"}),
            "modelo": forms.NumberInput(attrs={"class": "form-control"}),
        }
