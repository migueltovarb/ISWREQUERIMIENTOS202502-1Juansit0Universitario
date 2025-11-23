"""
Views para autenticación de usuarios
HU004-005: Login y Logout de usuarios
"""

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import SesionAuditoria
from django.contrib import admin as django_admin


def login_view(request):
    """
    Vista de login para todos los usuarios (HU004)
    """
    # Si ya está autenticado, redirigir al dashboard
    if request.user.is_authenticated:
        return redirect('autenticacion:dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        # Intentar autenticar
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            # Login exitoso
            login(request, user)
            
            # Registrar auditoría
            SesionAuditoria.objects.create(
                usuario=user,
                accion='LOGIN',
                direccion_ip=get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', '')[:200],
                exito=True,
                mensaje=f'Login exitoso como {user.perfil.rol.get_nombre_display()}'
            )
            
            messages.success(request, f'¡Bienvenido, {user.get_full_name()}!')

            next_url = request.POST.get('next') or request.GET.get('next')
            if next_url:
                return redirect(next_url)
            # Redirigir según rol
            return redirect('autenticacion:dashboard')
        else:
            # Login fallido
            SesionAuditoria.objects.create(
                usuario=None,
                accion='LOGIN',
                direccion_ip=get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', '')[:200],
                exito=False,
                mensaje=f'Intento fallido con username: {username}'
            )
            messages.error(request, 'Usuario o contraseña incorrectos')
    
    return render(request, 'autenticacion/login.html')


@login_required
def logout_view(request):
    """
    Vista de logout (HU005)
    """
    # Registrar auditoría antes de cerrar sesión
    SesionAuditoria.objects.create(
        usuario=request.user,
        accion='LOGOUT',
        direccion_ip=get_client_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT', '')[:200],
        exito=True,
        mensaje='Logout exitoso'
    )
    
    username = request.user.get_full_name()
    logout(request)
    messages.success(request, f'Hasta pronto, {username}')
    return redirect('autenticacion:login')


@login_required
def dashboard_view(request):
    """
    Dashboard principal - redirige según el rol del usuario
    """
    user = request.user
    
    # Verificar que tenga perfil
    if not hasattr(user, 'perfil'):
        messages.error(request, 'Tu cuenta no tiene un perfil asignado. Contacta al administrador.')
        return redirect('autenticacion:logout')
    
    rol = user.perfil.rol.nombre
    
    # Obtener estadísticas del usuario
    from datetime import date
    from reservas.models import Reserva
    
    reservas_activas = Reserva.objects.filter(
        usuario=user,
        fecha__gte=date.today(),
        estado__in=['CONFIRMADA', 'EN_CURSO']
    ).count()
    
    # Redirigir según rol
    if rol == 'ADMINISTRADOR':
        from reservas.models import Reserva
        from datetime import date
        reservas_activas_total = Reserva.objects.filter(
            fecha__gte=date.today(),
            estado__in=['CONFIRMADA', 'EN_CURSO']
        ).count()
        admin_app_list = django_admin.site.get_app_list(request)
        return render(request, 'autenticacion/dashboard_admin.html', {
            'user': user,
            'perfil': user.perfil,
            'reservas_activas_total': reservas_activas_total,
            'admin_app_list': admin_app_list,
        })
    elif rol == 'PROFESOR':
        return render(request, 'autenticacion/dashboard_profesor.html', {
            'user': user,
            'perfil': user.perfil,
            'reservas_activas': reservas_activas,
        })
    else:  # ESTUDIANTE
        return render(request, 'autenticacion/dashboard_estudiante.html', {
            'user': user,
            'perfil': user.perfil,
            'reservas_activas': reservas_activas,
        })


def get_client_ip(request):
    """
    Obtener la IP del cliente para auditoría
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip
