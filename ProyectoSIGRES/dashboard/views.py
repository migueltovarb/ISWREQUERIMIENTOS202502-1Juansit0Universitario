from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Count
from django.contrib.auth.models import Group, Permission
from salas.models import Sala
from reservas.models import Reserva
from notificaciones.utils import enviar_recordatorio
from autenticacion.models import PerfilUsuario, Rol, SesionAuditoria
from penalizaciones.models import Penalizacion


def _require_admin(request):
    if not request.user.is_authenticated or not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Acceso restringido para administradores')
        return False
    return True


@login_required
def admin_usuarios(request):
    if not _require_admin(request):
        return redirect('autenticacion:dashboard')
    if request.method == 'POST' and request.POST.get('action') == 'create':
        username = request.POST.get('username')
        password = request.POST.get('password')
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        email = request.POST.get('email', '')
        is_staff = request.POST.get('is_staff') == 'on'
        is_superuser = request.POST.get('is_superuser') == 'on'
        if username and password:
            u, created = User.objects.get_or_create(username=username, defaults={
                'first_name': first_name,
                'last_name': last_name,
                'email': email,
                'is_staff': is_staff,
                'is_superuser': is_superuser,
            })
            u.set_password(password)
            u.is_staff = is_staff
            u.is_superuser = is_superuser
            u.save()
            messages.success(request, 'Usuario creado/actualizado correctamente')
            return redirect('dashboard:admin_usuarios')
        messages.error(request, 'Debe indicar usuario y contraseña')
    usuarios = User.objects.all().order_by('-is_superuser', '-is_staff', 'username')
    return render(request, 'dashboard/admin_usuarios.html', { 'usuarios': usuarios })


@login_required
def admin_salas(request):
    if not _require_admin(request):
        return redirect('autenticacion:dashboard')
    salas = Sala.objects.all().order_by('edificio__codigo', 'nombre')
    return render(request, 'dashboard/admin_salas.html', { 'salas': salas })


@login_required
def admin_reservas(request):
    if not _require_admin(request):
        return redirect('autenticacion:dashboard')
    if request.method == 'POST' and request.POST.get('action') == 'recordatorio':
        reserva_id = request.POST.get('reserva_id')
        try:
            r = Reserva.objects.select_related('usuario', 'sala').get(id=int(reserva_id))
            enviar_recordatorio(r, forzar=True)
            messages.success(request, f'Recordatorio enviado para R-{r.id:05d}')
        except Exception as e:
            messages.error(request, f'Error al enviar recordatorio: {str(e)}')
        return redirect('dashboard:admin_reservas')
    reservas = Reserva.objects.select_related('usuario', 'sala').order_by('-fecha', '-hora_inicio')[:200]
    return render(request, 'dashboard/admin_reservas.html', { 'reservas': reservas })


@login_required
def admin_autenticacion(request):
    if not _require_admin(request):
        return redirect('autenticacion:dashboard')
    groups = Group.objects.all().order_by('name')
    perms = Permission.objects.select_related('content_type').order_by('content_type__app_label', 'codename')
    return render(request, 'dashboard/admin_autenticacion.html', {
        'groups': groups,
        'permissions': perms,
    })


@login_required
def admin_perfiles(request):
    if not _require_admin(request):
        return redirect('autenticacion:dashboard')
    if request.method == 'POST':
        action = request.POST.get('action')
        perfil_id = request.POST.get('perfil_id')
        try:
            perfil = PerfilUsuario.objects.select_related('user').get(id=int(perfil_id))
            if action == 'bloquear':
                perfil.bloquear_usuario('Bloqueo manual por administrador')
                messages.success(request, f'Usuario {perfil.user.username} bloqueado')
            elif action == 'desbloquear':
                perfil.desbloquear_usuario()
                messages.success(request, f'Usuario {perfil.user.username} desbloqueado')
            else:
                messages.error(request, 'Acción inválida')
        except Exception as e:
            messages.error(request, f'Error en la acción sobre el perfil: {str(e)}')
        return redirect('dashboard:admin_perfiles')
    perfiles = (
        PerfilUsuario.objects
        .select_related('user', 'rol')
        .annotate(penalizaciones_count=Count('user__penalizaciones'))
        .order_by('user__last_name', 'user__first_name')
    )
    return render(request, 'dashboard/admin_perfiles.html', { 'perfiles': perfiles })


@login_required
def admin_roles(request):
    if not _require_admin(request):
        return redirect('autenticacion:dashboard')
    roles = Rol.objects.all().order_by('nombre')
    return render(request, 'dashboard/admin_roles.html', { 'roles': roles })


@login_required
def admin_auditorias(request):
    if not _require_admin(request):
        return redirect('autenticacion:dashboard')
    auditorias = SesionAuditoria.objects.select_related('usuario').order_by('-fecha_hora')[:200]
    return render(request, 'dashboard/admin_auditorias.html', { 'auditorias': auditorias })

@login_required
def admin_penalizaciones(request):
    if not _require_admin(request):
        return redirect('autenticacion:dashboard')
    if request.method == 'POST' and request.POST.get('action') == 'create':
        username = request.POST.get('username')
        user_id = request.POST.get('user_id')
        tipo = request.POST.get('tipo')
        reserva_id = request.POST.get('reserva_id')
        motivo = request.POST.get('motivo', '')
        try:
            usuario = None
            if user_id:
                usuario = User.objects.get(id=int(user_id))
            elif username:
                usuario = User.objects.get(username=username)
            else:
                raise ValueError('Debe indicar usuario')
            perfil = getattr(usuario, 'perfil', None)
            if not perfil or getattr(perfil.rol, 'nombre', '') != 'ESTUDIANTE':
                raise ValueError('Solo se puede penalizar a usuarios con rol Estudiante')
            reserva = None
            if reserva_id:
                try:
                    reserva = Reserva.objects.get(id=int(reserva_id))
                except (ValueError, Reserva.DoesNotExist):
                    reserva = None
            if tipo == 'INASISTENCIA':
                Penalizacion.registrar_inasistencia(usuario, reserva, motivo or 'Inasistencia registrada por administrador')
            elif tipo == 'CANCELACION_TARDIA':
                Penalizacion.registrar_cancelacion_tardia(usuario, reserva, motivo or 'Cancelación tardía registrada por administrador')
            else:
                raise ValueError('Tipo de penalización inválido')
            messages.success(request, 'Penalización registrada correctamente')
            return redirect('dashboard:admin_penalizaciones')
        except Exception as e:
            messages.error(request, f'Error al registrar penalización: {str(e)}')
    elif request.method == 'POST' and request.POST.get('action') == 'delete':
        penalizacion_id = request.POST.get('penalizacion_id')
        try:
            p = Penalizacion.objects.select_related('usuario').get(id=int(penalizacion_id))
            usuario = p.usuario
            p.delete()
            Penalizacion.recalcular_bloqueo(usuario)
            messages.success(request, 'Penalización eliminada correctamente')
            return redirect('dashboard:admin_penalizaciones')
        except Exception as e:
            messages.error(request, f'Error al eliminar penalización: {str(e)}')
    penalizaciones = Penalizacion.objects.select_related('usuario', 'reserva').order_by('-creada_en')[:200]
    usuarios = User.objects.filter(perfil__rol__nombre='ESTUDIANTE').order_by('username')
    reservas = Reserva.objects.select_related('usuario', 'sala').order_by('-fecha', '-hora_inicio')[:200]
    return render(request, 'dashboard/admin_penalizaciones.html', {
        'penalizaciones': penalizaciones,
        'usuarios': usuarios,
        'reservas': reservas,
    })
