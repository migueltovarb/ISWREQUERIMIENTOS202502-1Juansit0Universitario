from django.core.management.base import BaseCommand
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from reservas.models import Reserva
from datetime import datetime, timedelta


class Command(BaseCommand):
    help = 'Envía recordatorios 30 minutos antes del inicio de cada reserva (HU031)'

    def handle(self, *args, **options):
        ahora = timezone.localtime(timezone.now())
        limite_superior = ahora + timedelta(minutes=30)

        reservas = Reserva.objects.filter(
            estado='CONFIRMADA',
            recordatorio_enviado=False,
        )

        enviadas = 0
        for r in reservas:
            inicio = timezone.localtime(timezone.make_aware(datetime.combine(r.fecha, r.hora_inicio)))
            if ahora <= inicio <= limite_superior:
                destinatario = getattr(r.usuario, 'email', None) or getattr(getattr(r.usuario, 'perfil', None), 'correo_institucional', None)
                asunto = 'Recordatorio de Reserva - SIGRES'
                mensaje = (
                    f"Tu reserva inicia pronto.\n\n"
                    f"Código: R-{r.id:05d}\n"
                    f"Sala: {r.sala}\n"
                    f"Fecha: {r.fecha} {r.hora_inicio}-{r.hora_fin}\n"
                )
                if destinatario:
                    send_mail(asunto, mensaje, settings.DEFAULT_FROM_EMAIL, [destinatario], fail_silently=True)
                r.recordatorio_enviado = True
                r.save(update_fields=['recordatorio_enviado'])
                enviadas += 1

        self.stdout.write(self.style.SUCCESS(f'Recordatorios enviados: {enviadas}'))
