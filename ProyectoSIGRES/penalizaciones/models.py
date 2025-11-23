from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from autenticacion.models import PerfilUsuario


class Penalizacion(models.Model):
    TIPOS = [
        ('INASISTENCIA', 'Inasistencia a la reserva'),
        ('CANCELACION_TARDIA', 'Cancelación tardía'),
    ]

    usuario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='penalizaciones'
    )
    reserva = models.ForeignKey(
        'reservas.Reserva',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='penalizaciones'
    )
    tipo = models.CharField(max_length=20, choices=TIPOS)
    motivo = models.TextField(blank=True)
    creada_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-creada_en']
        indexes = [
            models.Index(fields=['usuario', 'tipo']),
            models.Index(fields=['-creada_en']),
        ]

    def __str__(self):
        return f"{self.usuario.username} - {self.get_tipo_display()} - {self.creada_en.strftime('%Y-%m-%d %H:%M')}"

    @classmethod
    def registrar_inasistencia(cls, usuario, reserva=None, motivo='Inasistencia a la reserva'):
        if not cls._es_estudiante(usuario):
            raise ValueError('Solo se puede penalizar a usuarios con rol Estudiante')
        instancia = cls.objects.create(usuario=usuario, reserva=reserva, tipo='INASISTENCIA', motivo=motivo)
        cls._evaluar_bloqueo(instancia.usuario)
        return instancia

    @classmethod
    def registrar_cancelacion_tardia(cls, usuario, reserva=None, motivo='Cancelación tardía (<30 min)'):
        if not cls._es_estudiante(usuario):
            raise ValueError('Solo se puede penalizar a usuarios con rol Estudiante')
        instancia = cls.objects.create(usuario=usuario, reserva=reserva, tipo='CANCELACION_TARDIA', motivo=motivo)
        cls._evaluar_bloqueo(instancia.usuario)
        return instancia

    @staticmethod
    def _umbral_bloqueo():
        return 1

    @classmethod
    def _evaluar_bloqueo(cls, usuario):
        total = cls.objects.filter(usuario=usuario).count()
        perfil = getattr(usuario, 'perfil', None)
        if not perfil:
            return
        if total >= cls._umbral_bloqueo() and not perfil.bloqueado:
            motivo = f"Usuario bloqueado por alcanzar {total} penalizaciones"
            perfil.bloquear_usuario(motivo)
        elif total < cls._umbral_bloqueo() and perfil.bloqueado:
            perfil.desbloquear_usuario()

    @classmethod
    def recalcular_bloqueo(cls, usuario):
        """Recalcula el estado de bloqueo tras cambios de penalizaciones"""
        cls._evaluar_bloqueo(usuario)

    @staticmethod
    def _es_estudiante(usuario):
        try:
            perfil = usuario.perfil
            return perfil.rol and getattr(perfil.rol, 'nombre', '') == 'ESTUDIANTE'
        except PerfilUsuario.DoesNotExist:
            return False

# Create your models here.
