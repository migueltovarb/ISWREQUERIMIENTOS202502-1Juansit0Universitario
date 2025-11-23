"""
Modelos para el sistema de autenticaci\u00f3n y gesti\u00f3n de roles de SIGRES
HU001-003: Definici\u00f3n de roles (Estudiante, Profesor, Administrador)
HU004-005: Autenticaci\u00f3n y gesti\u00f3n de sesiones
"""

from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Rol(models.Model):
    """
    Modelo para definir los roles del sistema (HU001-003)
    Roles: Estudiante, Profesor, Administrador
    """
    ROLES_CHOICES = [
        ('ESTUDIANTE', 'Estudiante'),
        ('PROFESOR', 'Profesor'),
        ('ADMINISTRADOR', 'Administrador'),
    ]
    
    nombre = models.CharField(
        max_length=20,
        choices=ROLES_CHOICES,
        unique=True,
        verbose_name='Nombre del Rol'
    )
    descripcion = models.TextField(
        verbose_name='Descripci\u00f3n',
        help_text='Descripci\u00f3n detallada de los permisos del rol'
    )
    creado_en = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Creaci\u00f3n')
    actualizado_en = models.DateTimeField(auto_now=True, verbose_name='\u00daltima Actualizaci\u00f3n')
    
    class Meta:
        verbose_name = 'Rol'
        verbose_name_plural = 'Roles'
        ordering = ['nombre']
    
    def __str__(self):
        return self.get_nombre_display()
    
    def puede_reservar_laboratorio(self):
        """Verifica si el rol puede reservar laboratorios (HU026)"""
        return self.nombre in ['PROFESOR', 'ADMINISTRADOR']
    
    def puede_crear_multiples_reservas(self):
        """Verifica si el rol puede crear m\u00faltiples reservas (HU039)"""
        return self.nombre in ['PROFESOR', 'ADMINISTRADOR']
    
    def es_administrador(self):
        """Verifica si el rol es administrador"""
        return self.nombre == 'ADMINISTRADOR'


class PerfilUsuario(models.Model):
    """
    Extensi\u00f3n del modelo User de Django para SIGRES
    Asocia un usuario con un rol y datos adicionales
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='perfil',
        verbose_name='Usuario'
    )
    rol = models.ForeignKey(
        Rol,
        on_delete=models.PROTECT,
        related_name='usuarios',
        verbose_name='Rol del Usuario'
    )
    correo_institucional = models.EmailField(
        unique=True,
        verbose_name='Correo Institucional',
        help_text='Correo institucional @ucc.edu.co'
    )
    codigo_institucional = models.CharField(
        max_length=20,
        unique=True,
        verbose_name='C\u00f3digo Institucional',
        help_text='C\u00f3digo \u00fanico del estudiante o empleado'
    )
    telefono = models.CharField(
        max_length=15,
        blank=True,
        null=True,
        verbose_name='Tel\u00e9fono'
    )
    activo = models.BooleanField(
        default=True,
        verbose_name='Usuario Activo',
        help_text='Usuario desactivado no puede hacer reservas'
    )
    bloqueado = models.BooleanField(
        default=False,
        verbose_name='Usuario Bloqueado',
        help_text='Bloqueado por penalizaciones (HU025)'
    )
    fecha_bloqueo = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de Bloqueo'
    )
    motivo_bloqueo = models.TextField(
        blank=True,
        verbose_name='Motivo del Bloqueo'
    )
    creado_en = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Creaci\u00f3n')
    actualizado_en = models.DateTimeField(auto_now=True, verbose_name='\u00daltima Actualizaci\u00f3n')
    
    class Meta:
        verbose_name = 'Perfil de Usuario'
        verbose_name_plural = 'Perfiles de Usuario'
        ordering = ['user__last_name', 'user__first_name']
    
    def __str__(self):
        return f"{self.user.get_full_name()} ({self.rol})"
    
    def puede_reservar(self):
        if not self.activo:
            return False
        try:
            from penalizaciones.models import Penalizacion
            total = Penalizacion.objects.filter(usuario=self.user).count()
            if total >= Penalizacion._umbral_bloqueo():
                if not self.bloqueado:
                    self.bloquear_usuario(f"Usuario bloqueado por alcanzar {total} penalizaciones")
                return False
        except Exception:
            pass
        return not self.bloqueado
    
    def bloquear_usuario(self, motivo):
        """Bloquea al usuario por penalizaciones (HU025)"""
        from django.utils import timezone
        self.bloqueado = True
        self.fecha_bloqueo = timezone.now()
        self.motivo_bloqueo = motivo
        self.save()
    
    def desbloquear_usuario(self):
        """Desbloquea al usuario"""
        self.bloqueado = False
        self.fecha_bloqueo = None
        self.motivo_bloqueo = ''
        self.save()


class SesionAuditoria(models.Model):
    """
    Modelo para auditar inicios y cierres de sesi\u00f3n (HU004-005)
    """
    ACCION_CHOICES = [
        ('LOGIN', 'Inicio de Sesi\u00f3n'),
        ('LOGOUT', 'Cierre de Sesi\u00f3n'),
        ('EXPIRACION', 'Expiraci\u00f3n de Sesi\u00f3n'),
        ('BLOQUEO', 'Bloqueo de Sesi\u00f3n'),
    ]
    
    usuario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sesiones',
        verbose_name='Usuario',
        null=True,
        blank=True
    )
    accion = models.CharField(
        max_length=15,
        choices=ACCION_CHOICES,
        verbose_name='Acci\u00f3n'
    )
    direccion_ip = models.GenericIPAddressField(
        null=True,
        blank=True,
        verbose_name='Direcci\u00f3n IP'
    )
    user_agent = models.TextField(
        blank=True,
        verbose_name='Navegador/Dispositivo'
    )
    exito = models.BooleanField(
        default=True,
        verbose_name='Acci\u00f3n Exitosa'
    )
    mensaje = models.TextField(
        blank=True,
        verbose_name='Mensaje/Detalles'
    )
    fecha_hora = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha y Hora'
    )
    
    class Meta:
        verbose_name = 'Auditor\u00eda de Sesi\u00f3n'
        verbose_name_plural = 'Auditor\u00edas de Sesiones'
        ordering = ['-fecha_hora']
        indexes = [
            models.Index(fields=['-fecha_hora']),
            models.Index(fields=['usuario', '-fecha_hora']),
        ]
    
    def __str__(self):
        return f"{self.usuario.username} - {self.get_accion_display()} - {self.fecha_hora.strftime('%Y-%m-%d %H:%M')}"


# Signals para crear autom\u00e1ticamente el perfil del usuario
@receiver(post_save, sender=User)
def crear_perfil_usuario(sender, instance, created, **kwargs):
    """
    Crea autom\u00e1ticamente un perfil cuando se crea un usuario
    """
    if created and not hasattr(instance, 'perfil'):
        # Obtener o crear rol por defecto (Estudiante)
        rol_estudiante, _ = Rol.objects.get_or_create(
            nombre='ESTUDIANTE',
            defaults={'descripcion': 'Rol de estudiante con permisos b\u00e1sicos'}
        )
        # Nota: el correo_institucional y codigo_institucional deber\u00e1n
        # ser actualizados manualmente o durante el proceso de registro
        try:
            PerfilUsuario.objects.create(
                user=instance,
                rol=rol_estudiante,
                correo_institucional=instance.email if instance.email else f"{instance.username}@ucc.edu.co",
                codigo_institucional=instance.username
            )
        except Exception as e:
            # Si hay error (e.g., correo duplicado), no crear perfil autom\u00e1ticamente
            pass
