from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('panel-admin/usuarios/', views.admin_usuarios, name='admin_usuarios'),
    path('panel-admin/salas/', views.admin_salas, name='admin_salas'),
    path('panel-admin/reservas/', views.admin_reservas, name='admin_reservas'),
    path('panel-admin/autenticacion/', views.admin_autenticacion, name='admin_autenticacion'),
    path('panel-admin/perfiles/', views.admin_perfiles, name='admin_perfiles'),
    path('panel-admin/roles/', views.admin_roles, name='admin_roles'),
    path('panel-admin/auditorias/', views.admin_auditorias, name='admin_auditorias'),
    path('panel-admin/penalizaciones/', views.admin_penalizaciones, name='admin_penalizaciones'),
]
