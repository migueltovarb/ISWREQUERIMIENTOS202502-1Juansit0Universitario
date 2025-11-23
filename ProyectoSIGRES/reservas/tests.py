from django.test import TestCase
from django.utils import timezone
from django.core.management import call_command
from django.contrib.auth.models import User
from datetime import date, time, timedelta
from salas.models import Sala, TipoSala, Edificio
from reservas.models import Reserva
from penalizaciones.models import Penalizacion


class ReservasRecordatorioPenalizacionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='u1', password='p', email='u1@ucc.edu.co')
        tipo = TipoSala.objects.create(nombre='ESTUDIO', requiere_autorizacion_especial=False)
        edificio = Edificio.objects.create(nombre='Edificio A', codigo='A')
        self.sala = Sala.objects.create(nombre='S1', codigo='A-S1', capacidad=4, activa=True, estado='DISPONIBLE', tipo=tipo, edificio=edificio)

    def test_recordatorio_enviado_por_comando(self):
        inicio = timezone.localtime(timezone.now()) + timedelta(minutes=20)
        r = Reserva.objects.create(
            usuario=self.user,
            sala=self.sala,
            fecha=inicio.date(),
            hora_inicio=inicio.time().replace(second=0, microsecond=0),
            hora_fin=(inicio + timedelta(hours=1)).time().replace(second=0, microsecond=0),
            proposito='Estudio',
            num_personas=2,
            estado='CONFIRMADA'
        )
        call_command('enviar_recordatorios')
        r.refresh_from_db()
        self.assertTrue(r.recordatorio_enviado)

    def test_cancelacion_tardia_registra_penalizacion(self):
        inicio = timezone.localtime(timezone.now()) + timedelta(minutes=10)
        r = Reserva.objects.create(
            usuario=self.user,
            sala=self.sala,
            fecha=inicio.date(),
            hora_inicio=inicio.time().replace(second=0, microsecond=0),
            hora_fin=(inicio + timedelta(hours=1)).time().replace(second=0, microsecond=0),
            proposito='Estudio',
            num_personas=2,
            estado='CONFIRMADA'
        )
        r.cancelar(self.user, motivo='Prueba')
        self.assertTrue(Penalizacion.objects.filter(usuario=self.user, reserva=r, tipo='CANCELACION_TARDIA').exists())

# Create your tests here.
