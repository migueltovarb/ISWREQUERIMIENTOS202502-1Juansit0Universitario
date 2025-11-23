"""
Modelos para la gesti\u00f3n de salas y recursos
HU010-013: Gesti\u00f3n de salas (crear, editar, eliminar, configurar atributos)
"""

from django.db import models
from django.core.validators import MinValueValidator
from django.contrib.auth.models import User


class Edificio(models.Model):
    """
    Modelo para representar edificios del campus
    """
    nombre = models.CharField(
        max_length=100,
        unique=True,
        verbose_name='Nombre del Edificio'
    )
    codigo = models.CharField(
        max_length=10,
        unique=True,
        verbose_name='C\u00f3digo',
        help_text='C\u00f3digo corto del edificio (ej: A, B, C1)'
    )
    direccion = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Direcci\u00f3n'
    )
    descripcion = models.TextField(
        blank=True,
        verbose_name='Descripci\u00f3n'
    )
    activo = models.BooleanField(
        default=True,
        verbose_name='Activo'
    )
    creado_en = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Creaci\u00f3n')
    actualizado_en = models.DateTimeField(auto_now=True, verbose_name='\u00daltima Actualizaci\u00f3n')
    
    class Meta:
        verbose_name = 'Edificio'
        verbose_name_plural = 'Edificios'
        ordering = ['codigo']
    
    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


class TipoSala(models.Model):
    """
    Modelo para tipos de salas (HU013 - atributo tipo)
    """
    TIPO_CHOICES = [
        ('ESTUDIO', 'Sala de Estudio'),
        ('LABORATORIO', 'Laboratorio'),
        ('AUDITORIO', 'Auditorio'),
        ('CONFERENCIAS', 'Sala de Conferencias'),
        ('REUNION', 'Sala de Reuni\u00f3n'),
        ('COMPUTO', 'Sala de C\u00f3mputo'),
    ]
    
    nombre = models.CharField(
        max_length=30,
        choices=TIPO_CHOICES,
        unique=True,
        verbose_name='Tipo de Sala'
    )
    requiere_autorizacion_especial = models.BooleanField(
        default=False,
        verbose_name='Requiere Autorizaci\u00f3n Especial',
        help_text='Solo profesores/administradores (ej: laboratorios)'
    )
    descripcion = models.TextField(
        blank=True,
        verbose_name='Descripci\u00f3n'
    )
    creado_en = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Creaci\u00f3n')
    
    class Meta:
        verbose_name = 'Tipo de Sala'
        verbose_name_plural = 'Tipos de Sala'
        ordering = ['nombre']
    
    def __str__(self):
        return self.get_nombre_display()


class Equipamiento(models.Model):
    """
    Cat\u00e1logo de equipamiento disponible en salas (HU013)
    """
    nombre = models.CharField(
        max_length=100,
        unique=True,
        verbose_name='Nombre del Equipamiento'
    )
    descripcion = models.TextField(
        blank=True,
        verbose_name='Descripci\u00f3n'
    )
    activo = models.BooleanField(
        default=True,
        verbose_name='Disponible'
    )
    creado_en = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Creaci\u00f3n')
    
    class Meta:
        verbose_name = 'Equipamiento'
        verbose_name_plural = 'Equipamientos'
        ordering = ['nombre']
    
    def __str__(self):
        return self.nombre


class Sala(models.Model):
    """
    Modelo principal para salas (HU010-013)
    Atributos obligatorios: nombre, capacidad, edificio, equipamiento, estado, tipo
    """
    ESTADO_CHOICES = [
        ('DISPONIBLE', 'Disponible'),
        ('MANTENIMIENTO', 'En Mantenimiento'),
        ('FUERA_SERVICIO', 'Fuera de Servicio'),
    ]
    
    # Atributos b\u00e1sicos (HU010, HU013)
    nombre = models.CharField(
        max_length=100,
        verbose_name='Nombre de la Sala',
        help_text='Nombre o n\u00famero de la sala'
    )
    codigo = models.CharField(
        max_length=20,
        unique=True,
        verbose_name='C\u00f3digo \u00danico',
        help_text='C\u00f3digo \u00fanico de identificaci\u00f3n'
    )
    edificio = models.ForeignKey(
        Edificio,
        on_delete=models.PROTECT,
        related_name='salas',
        verbose_name='Edificio'
    )
    piso = models.CharField(
        max_length=10,
        blank=True,
        verbose_name='Piso/Nivel'
    )
    tipo = models.ForeignKey(
        TipoSala,
        on_delete=models.PROTECT,
        related_name='salas',
        verbose_name='Tipo de Sala'
    )
    
    # Capacidad (HU013 - validaci\u00f3n capacidad >= 1)
    capacidad = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name='Capacidad M\u00e1xima',
        help_text='N\u00famero m\u00e1ximo de personas'
    )
    
    # Equipamiento (relaci\u00f3n ManyToMany)
    equipamiento = models.ManyToManyField(
        Equipamiento,
        related_name='salas',
        blank=True,
        verbose_name='Equipamiento Disponible'
    )
    
    # Estado (HU013, HU027-028)
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default='DISPONIBLE',
        verbose_name='Estado Actual'
    )
    motivo_estado = models.TextField(
        blank=True,
        verbose_name='Motivo del Estado',
        help_text='Raz\u00f3n del mantenimiento o fuera de servicio'
    )
    
    # Informaci\u00f3n adicional
    descripcion = models.TextField(
        blank=True,
        verbose_name='Descripci\u00f3n'
    )
    imagen = models.ImageField(
        upload_to='salas/',
        blank=True,
        null=True,
        verbose_name='Imagen de la Sala'
    )
    notas = models.TextField(
        blank=True,
        verbose_name='Notas Adicionales'
    )
    
    # Control
    activa = models.BooleanField(
        default=True,
        verbose_name='Sala Activa'
    )
    creada_por = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='salas_creadas',
        verbose_name='Creada por'
    )
    creada_en = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Creaci\u00f3n')
    actualizada_en = models.DateTimeField(auto_now=True, verbose_name='\u00daltima Actualizaci\u00f3n')
    
    class Meta:
        verbose_name = 'Sala'
        verbose_name_plural = 'Salas'
        ordering = ['edificio__codigo', 'nombre']
        unique_together = [['nombre', 'edificio']]  # Nombre \u00fanico por edificio
        indexes = [
            models.Index(fields=['estado', 'activa']),
            models.Index(fields=['edificio', 'tipo']),
        ]
    
    def __str__(self):
        return f"{self.edificio.codigo}-{self.nombre}"
    
    def get_nombre_completo(self):
        """Retorna nombre completo con edificio y piso"""
        piso_str = f", Piso {self.piso}" if self.piso else ""
        return f"{self.edificio.nombre} - {self.nombre}{piso_str}"
    
    def esta_disponible(self):
        """Verifica si la sala est\u00e1 disponible para reservas"""
        return self.activa and self.estado == 'DISPONIBLE'
    
    def marcar_mantenimiento(self, motivo, usuario=None):
        """Marca la sala en mantenimiento (HU027)"""
        self.estado = 'MANTENIMIENTO'
        self.motivo_estado = motivo
        self.save()
        
        # Crear registro de mantenimiento
        from mantenimiento.models import MantenimientoSala
        MantenimientoSala.objects.create(
            sala=self,
            motivo=motivo,
            iniciado_por=usuario,
            estado='INICIADO'
        )
    
    def marcar_fuera_servicio(self, motivo):
        """Marca la sala fuera de servicio (HU027)"""
        self.estado = 'FUERA_SERVICIO'
        self.motivo_estado = motivo
        self.save()
    
    def volver_disponible(self):
        """Retorna la sala a estado disponible"""
        self.estado = 'DISPONIBLE'
        self.motivo_estado = ''
        self.save()
    
    def get_equipamiento_list(self):
        """Retorna lista de nombres de equipamiento"""
        return ", ".join([eq.nombre for eq in self.equipamiento.all()])
