from django.shortcuts import render, HttpResponseRedirect, get_object_or_404
from .forms import VehiculoForm
from .models import vehiculo

def create_view(request):
    form = VehiculoForm(request.POST or None)
    if form.is_valid():
        form.save()
        return HttpResponseRedirect("/")
    return render(request, "create_view.html", {"form": form})

def list_view(request):
    context = {}
    context["dataset"] = vehiculo.objects.all()
    return render(request, "list_view.html", context)

def update_view(request, id):
    context = {}
    obj = get_object_or_404(vehiculo, id=id)
    form = VehiculoForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        return HttpResponseRedirect("/")
    context["form"] = form
    return render(request, "update_view.html", context)

def delete_view(request, id):
    context = {}
    obj = get_object_or_404(vehiculo, id=id)
    if request.method == "POST":
        obj.delete()
        return HttpResponseRedirect("/")
    return render(request, "delete_view.html", context)

# Create your views here.
