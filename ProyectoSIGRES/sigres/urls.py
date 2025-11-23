"""
URL Configuration para SIGRES
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/login/', RedirectView.as_view(url='/auth/login/?next=/admin/', permanent=False)),
    path('admin/', admin.site.urls),
    path('', RedirectView.as_view(url='/auth/login/', permanent=False), name='home'),
    path('auth/', include('autenticacion.urls')),
    path('', include('dashboard.urls')),
    path('disponibilidad/', include('disponibilidad.urls')),
    path('reservas/', include('reservas.urls')),
]

# Servir archivos media en desarrollo
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Personalizar títulos del admin
admin.site.site_header = "SIGRES - Administración"
admin.site.site_title = "SIGRES Admin"
admin.site.index_title = "Sistema Integrado de Gestión de Reservas de Salas"
