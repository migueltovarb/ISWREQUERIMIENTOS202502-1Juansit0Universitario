"""
Views para reservas de usuarios
HU016-023: Crear, ver, modificar y cancelar reservas
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import datetime, time, date, timedelta
from .models import Reserva
from salas.models import Sala


@login_required
def mis_reservas(request):
    """
    Ver mis reservas (HU017-018)
    """
    usuario = request.user
    
    # Reservas futuras y actuales
    hoy = date.today()
    reservas_activas = Reserva.objects.filter(
        usuario=usuario,
        fecha__gte=hoy,
        estado__in=['PENDIENTE', 'CONFIRMADA', 'EN_CURSO']
    ).order_by('fecha', 'hora_inicio')
    
    # Historial (pasadas y canceladas)
    reservas_pasadas = Reserva.objects.filter(
        usuario=usuario
    ).filter(
        fecha__lt=hoy
    ).order_by('-fecha', '-hora_inicio')[:10]
    
    reservas_canceladas = Reserva.objects.filter(
        usuario=usuario,
        estado__in=['CANCELADA', 'NO_PRESENTADO']
    ).order_by('-cancelada_en')[:5]
    
    context = {
        'reservas_activas': reservas_activas,
        'reservas_pasadas': reservas_pasadas,
        'reservas_canceladas': reservas_canceladas,
    }
    
    return render(request, 'reservas/mis_reservas.html', context)


@login_required
def crear_reserva(request):
    """
    Crear nueva reserva (HU016)
    """
    # Verificar que el usuario puede reservar
    if not request.user.perfil.puede_reservar():
        messages.error(request, 'Tu cuenta está bloqueada o inactiva. No puedes hacer reservas.')
        return redirect('reservas:mis_reservas')
    
    if request.method == 'POST':
        try:
            # Obtener datos del formulario
            sala_id = request.POST.get('sala')
            fecha_str = request.POST.get('fecha')
            hora_inicio_str = request.POST.get('hora_inicio')
            hora_fin_str = request.POST.get('hora_fin')
            proposito = request.POST.get('proposito')
            num_personas = int(request.POST.get('num_personas'))
            recursos = request.POST.get('recursos_solicitados', '')
            
            # Validaciones
            sala = Sala.objects.get(id=sala_id)
            fecha = datetime.strptime(fecha_str, '%Y-%m-%d').date()
            hora_inicio = datetime.strptime(hora_inicio_str, '%H:%M').time()
            hora_fin = datetime.strptime(hora_fin_str, '%H:%M').time()
            
            # Validar que la sala esté disponible
            if not sala.esta_disponible():
                messages.error(request, f'La sala {sala} no está disponible actualmente.')
                return redirect('reservas:crear')
            
            # Validar capacidad
            if num_personas > sala.capacidad:
                messages.error(request, f'El número de personas ({num_personas}) excede la capacidad de la sala ({sala.capacidad}).')
                return redirect('reservas:crear')
            
            # Validar fecha futura
            if fecha < date.today():
                messages.error(request, 'No puedes reservar en fechas pasadas.')
                return redirect('reservas:crear')
            
            # Validar horario
            if hora_fin <= hora_inicio:
                messages.error(request, 'La hora de fin debe ser posterior a la hora de inicio.')
                return redirect('reservas:crear')
            
            # Verificar conflictos
            reserva_temp = Reserva(
                sala=sala,
                fecha=fecha,
                hora_inicio=hora_inicio,
                hora_fin=hora_fin
            )
            
            conflicto, reserva_conf = reserva_temp.esta_en_conflicto()
            if conflicto:
                messages.error(request, f'Ya existe una reserva en ese horario: {reserva_conf}')
                return redirect('reservas:crear')
            
            # Crear reserva
            reserva = Reserva.objects.create(
                usuario=request.user,
                sala=sala,
                fecha=fecha,
                hora_inicio=hora_inicio,
                hora_fin=hora_fin,
                proposito=proposito,
                num_personas=num_personas,
                recursos_solicitados=recursos,
                estado='CONFIRMADA'
            )
            
            # Auto-confirmar
            reserva.confirmar()
            
            messages.success(request, f'¡Reserva creada exitosamente! Código: R-{reserva.id:05d}')
            return redirect('reservas:mis_reservas')
            
        except Exception as e:
            messages.error(request, f'Error al crear la reserva: {str(e)}')
            return redirect('reservas:crear')
    
    # GET - mostrar formulario
    salas = Sala.objects.filter(activa=True, estado='DISPONIBLE').order_by('edificio__codigo', 'nombre')
    
    # Filtrar salas según rol
    if request.user.perfil.rol.nombre == 'ESTUDIANTE':
        # Estudiantes no pueden reservar laboratorios
        salas = salas.exclude(tipo__requiere_autorizacion_especial=True)
    
    # Obtener sala pre-seleccionada
    sala_seleccionada_id = request.GET.get('sala')
    if sala_seleccionada_id:
        try:
            sala_seleccionada_id = int(sala_seleccionada_id)
        except ValueError:
            sala_seleccionada_id = None
            
    context = {
        'salas': salas,
        'hoy': date.today().isoformat(),
        'max_fecha': (date.today() + timedelta(days=7)).isoformat(),
        'sala_seleccionada_id': sala_seleccionada_id,
    }
    
    return render(request, 'reservas/crear.html', context)


@login_required
def cancelar_reserva(request, reserva_id):
    """
    Cancelar una reserva (HU023)
    """
    reserva = get_object_or_404(Reserva, id=reserva_id)
    
    # Verificar permisos
    puede, mensaje = reserva.puede_cancelar(request.user)
    
    if not puede:
        messages.error(request, mensaje)
        return redirect('reservas:mis_reservas')
    
    if request.method == 'POST':
        motivo = request.POST.get('motivo', 'Cancelada por el usuario')
        try:
            reserva.cancelar(request.user, motivo)
            messages.success(request, 'Reserva cancelada exitosamente.')
        except Exception as e:
            messages.error(request, f'Error al cancelar: {str(e)}')
    
    return redirect('reservas:mis_reservas')
