"""
Views para disponibilidad de salas
HU014-015: Ver calendario y filtrar disponibilidad
"""

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from salas.models import Sala, Edificio, TipoSala, Equipamiento
from reservas.models import Reserva
from datetime import date, timedelta


@login_required
def calendario_view(request):
    """
    Vista del calendario de disponibilidad (HU014)
    """
    # Obtener filtros
    edificio_id = request.GET.get('edificio')
    tipo_id = request.GET.get('tipo')
    capacidad_min = request.GET.get('capacidad')
    equipamiento_ids = request.GET.getlist('equipamiento')
    
    # Filtrar salas
    salas = Sala.objects.filter(activa=True, estado='DISPONIBLE')
    
    if edificio_id:
        salas = salas.filter(edificio_id=edificio_id)
    
    if tipo_id:
        salas = salas.filter(tipo_id=tipo_id)
    
    if capacidad_min:
        try:
            salas = salas.filter(capacidad__gte=int(capacidad_min))
        except ValueError:
            pass
    
    if equipamiento_ids:
        for eq_id in equipamiento_ids:
            salas = salas.filter(equipamiento__id=eq_id)
    
    # Obtener datos para filtros
    edificios = Edificio.objects.filter(activo=True)
    tipos = TipoSala.objects.all()
    equipamientos = Equipamiento.objects.filter(activo=True)
    
    # Próximos 7 días
    hoy = date.today()
    dias = [hoy + timedelta(days=i) for i in range(7)]
    
    context = {
        'salas': salas,
        'edificios': edificios,
        'tipos': tipos,
        'equipamientos': equipamientos,
        'dias': dias,
        'filtros_activos': bool(edificio_id or tipo_id or capacidad_min or equipamiento_ids),
    }
    
    return render(request, 'disponibilidad/calendario.html', context)


@login_required
def disponibilidad_sala(request, sala_id):
    """
    Ver disponibilidad detallada de una sala específica
    """
    try:
        sala = Sala.objects.get(id=sala_id)
    except Sala.DoesNotExist:
        from django.contrib import messages
        from django.shortcuts import redirect
        messages.error(request, 'Sala no encontrada')
        return redirect('disponibilidad:calendario')
    
    # Obtener reservas de los próximos 7 días
    hoy = date.today()
    fecha_fin = hoy + timedelta(days=7)
    
    reservas = Reserva.objects.filter(
        sala=sala,
        fecha__gte=hoy,
        fecha__lte=fecha_fin,
        estado__in=['CONFIRMADA', 'EN_CURSO']
    ).order_by('fecha', 'hora_inicio')
    
    # Agrupar por día
    reservas_por_dia = {}
    for reserva in reservas:
        if reserva.fecha not in reservas_por_dia:
            reservas_por_dia[reserva.fecha] = []
        reservas_por_dia[reserva.fecha].append(reserva)
    
    # Crear estructura para el template
    calendario_semanal = []
    dias = [hoy + timedelta(days=i) for i in range(7)]
    
    for dia in dias:
        calendario_semanal.append({
            'fecha': dia,
            'reservas': reservas_por_dia.get(dia, [])
        })
    
    context = {
        'sala': sala,
        'calendario_semanal': calendario_semanal,
    }
    
    return render(request, 'disponibilidad/detalle_sala.html', context)
