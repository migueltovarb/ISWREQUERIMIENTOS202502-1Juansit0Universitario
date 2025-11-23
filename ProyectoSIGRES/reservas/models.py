"""
Modelos para el sistema de reservas
HU016-023: Gesti\u00f3n completa de reservas (crear, validar, modificar, cancelar)
"""

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from datetime import timedelta
from salas.models import Sala


class Reserva(models.Model):
    """
    Modelo principal de reservas (HU016-023)
    """
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente de Confirmaci\u00f3n'),
        ('CONFIRMADA', 'Confirmada'),
        ('EN_CURSO', 'En Curso'),
        ('COMPLETADA', 'Completada'),
        ('CANCELADA', 'Cancelada'),
        ('NO_PRESENTADO', 'No se Present\u00f3'),
    ]
    
    # Relaciones
    usuario = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='reservas',
        verbose_name='Usuario'
    )
    sala = models.ForeignKey(
        Sala,
        on_delete=models.PROTECT,
        related_name='reservas',
        verbose_name='Sala'
    )
    
    # Fecha y hora (HU016)
    fecha = models.DateField(verbose_name='Fecha de la Reserva')
    hora_inicio = models.TimeField(verbose_name='Hora de Inicio')
    hora_fin = models.TimeField(verbose_name='Hora de Fin')
    
    # Detalles de la reserva (HU016)
    proposito = models.CharField(
        max_length=120,
        verbose_name='Prop\u00f3sito',
        help_text='Descripci\u00f3n breve del uso (m\u00e1x 120 caracteres)'
    )
    num_personas = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name='N\u00famero de Personas',
        help_text='Cantidad de personas que usar\u00e1n la sala'
    )
    recursos_solicitados = models.TextField(
        blank=True,
        verbose_name='Recursos Solicitados',
        help_text='Equipamiento o recursos especiales necesarios'
    )
    observaciones = models.TextField(
        blank=True,
        verbose_name='Observaciones',
        help_text='Notas o comentarios adicionales'
    )
    
    # Estado y control
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default='PENDIENTE',
        verbose_name='Estado'
    )
    motivo_cancelacion = models.TextField(
        blank=True,
        verbose_name='Motivo de Cancelaci\u00f3n'
    )
    
    # Timestamps
    creada_en = models.DateTimeField(auto_now_add=True, verbose_name='Creada en')
    actualizada_en = models.DateTimeField(auto_now=True, verbose_name='Actualizada en')
    confirmada_en = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Confirmada en'
    )
    cancelada_en = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Cancelada en'
    )
    
    # Recordatorio (HU031)
    recordatorio_enviado = models.BooleanField(
        default=False,
        verbose_name='Recordatorio Enviado'
    )
    
    # Auditor\u00eda
    cancelada_por = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reservas_canceladas',
        verbose_name='Cancelada por'
    )
    
    class Meta:
        verbose_name = 'Reserva'
        verbose_name_plural = 'Reservas'
        ordering = ['-fecha', '-hora_inicio']
        indexes = [
            models.Index(fields=['fecha', 'hora_inicio']),
            models.Index(fields=['usuario', 'estado']),
            models.Index(fields=['sala', 'fecha', 'estado']),
        ]
    
    def __str__(self):
        return f"{self.sala} - {self.fecha} {self.hora_inicio}-{self.hora_fin} ({self.usuario.username})"
    
    def duracion_minutos(self):
        """Calcula la duraci\u00f3n de la reserva en minutos"""
        from datetime import datetime
        inicio = datetime.combine(self.fecha, self.hora_inicio)
        fin = datetime.combine(self.fecha, self.hora_fin)
        if fin < inicio:
            fin += timedelta(days=1)
        return int((fin - inicio).total_seconds() / 60)
    
    def puede_modificar(self, usuario):
        """Verifica si el usuario puede modificar esta reserva (HU022)"""
        # Solo el propietario puede modificar
        if self.usuario != usuario:
            return False, "Solo puede modificar sus propias reservas"
        
        # No se pueden modificar reservas canceladas o completadas
        if self.estado in ['CANCELADA', 'COMPLETADA', 'NO_PRESENTADO']:
            return False, f"No se puede modificar una reserva {self.get_estado_display().lower()}"
        
        # Verificar anticipaci\u00f3n m\u00ednima (BR-03)
        ahora = timezone.now()
        inicio_reserva = timezone.make_aware(
            timezone.datetime.combine(self.fecha, self.hora_inicio)
        )
        
        if (inicio_reserva - ahora).total_seconds() / 60 < 30:
            return False, "Debe modificar con al menos 30 minutos de anticipaci\u00f3n"
        
        return True, ""
    
    def puede_cancelar(self, usuario):
        """Verifica si el usuario puede cancelar esta reserva (HU023)"""
        # Solo el propietario puede cancelar
        if self.usuario != usuario:
            return False, "Solo puede cancelar sus propias reservas"
        
        # No se pueden cancelar reservas ya canceladas o completadas
        if self.estado in ['CANCELADA', 'COMPLETADA', 'NO_PRESENTADO']:
            return False, f"No se puede cancelar una reserva {self.get_estado_display().lower()}"
        
        return True, ""
    
    def confirmar(self):
        """Confirma la reserva (HU021)"""
        self.estado = 'CONFIRMADA'
        self.confirmada_en = timezone.now()
        self.save()
        
        # Enviar notificaci\u00f3n de confirmaci\u00f3n (HU029)
        from notificaciones.utils import enviar_confirmacion
        enviar_confirmacion(self)
    
    def cancelar(self, usuario, motivo=""):
        """Cancela la reserva (HU023)"""
        puede, mensaje = self.puede_cancelar(usuario)
        if not puede:
            raise ValueError(mensaje)
        
        self.estado = 'CANCELADA'
        self.cancelada_en = timezone.now()
        self.cancelada_por = usuario
        self.motivo_cancelacion = motivo
        self.save()
        
        # Enviar notificación de cancelación (HU030)
        from notificaciones.utils import enviar_cancelacion
        enviar_cancelacion(self)

        # Registrar penalización por cancelación tardía (<30 min)
        try:
            from datetime import datetime
            inicio_reserva = timezone.localtime(
                timezone.make_aware(
                    datetime.combine(self.fecha, self.hora_inicio)
                )
            )
            ahora_local = timezone.localtime(timezone.now())
            minutos_restantes = (inicio_reserva - ahora_local).total_seconds() / 60
            if minutos_restantes < 30:
                from penalizaciones.models import Penalizacion
                Penalizacion.registrar_cancelacion_tardia(self.usuario, self, motivo='Cancelación tardía (<30 min)')
        except Exception:
            pass
    
    def marcar_no_presentado(self):
        """Marca la reserva como no presentado (para penalizaciones - HU024)"""
        self.estado = 'NO_PRESENTADO'
        self.save()
        
        # Registrar penalización
        try:
            from penalizaciones.models import Penalizacion
            Penalizacion.registrar_inasistencia(self.usuario, self)
        except Exception:
            pass
    
    def esta_en_conflicto(self, fecha=None, hora_inicio=None, hora_fin=None, sala=None, excluir_id=None):
        """
        Verifica si hay conflictos con otras reservas
        Usado para validaci\u00f3n de disponibilidad (HU021)
        """
        fecha = fecha or self.fecha
        hora_inicio = hora_inicio or self.hora_inicio
        hora_fin = hora_fin or self.hora_fin
        sala = sala or self.sala
        
        # Buscar reservas confirmadas en la misma sala y fecha
        reservas_existentes = Reserva.objects.filter(
            sala=sala,
            fecha=fecha,
            estado__in=['CONFIRMADA', 'EN_CURSO']
        )
        
        if excluir_id:
            reservas_existentes = reservas_existentes.exclude(id=excluir_id)
        
        # Verificar solapamiento de horarios
        for reserva in reservas_existentes:
            if (hora_inicio < reserva.hora_fin and hora_fin > reserva.hora_inicio):
                return True, reserva
        
        return False, None


class ReservaMultiple(models.Model):
    """
    Agrupaci\u00f3n de reservas m\u00faltiples para profesores (HU039)
    """
    usuario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reservas_multiples',
        verbose_name='Profesor'
    )
    nombre = models.CharField(
        max_length=200,
        verbose_name='Nombre del Grupo',
        help_text='Ej: "Curso de Programaci\u00f3n - Semestre 2025-1"'
    )
    descripcion = models.TextField(
        blank=True,
        verbose_name='Descripci\u00f3n'
    )
    reservas = models.ManyToManyField(
        Reserva,
        related_name='grupo_multiple',
        verbose_name='Reservas Incluidas'
    )
    creada_en = models.DateTimeField(auto_now_add=True, verbose_name='Creada en')
    
    class Meta:
        verbose_name = 'Reserva M\u00faltiple'
        verbose_name_plural = 'Reservas M\u00faltiples'
        ordering = ['-creada_en']
    
    def __str__(self):
        return f"{self.nombre} - {self.usuario.get_full_name()}"
    
    def total_reservas(self):
        """Retorna el n\u00famero total de reservas en el grupo"""
        return self.reservas.count()
