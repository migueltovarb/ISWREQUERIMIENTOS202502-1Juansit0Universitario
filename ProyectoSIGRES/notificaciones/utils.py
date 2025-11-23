import logging
from django.core.mail import send_mail
from django.conf import settings


logger = logging.getLogger(__name__)


def _get_user_email(user):
    if getattr(user, 'email', None):
        return user.email
    perfil = getattr(user, 'perfil', None)
    if perfil and getattr(perfil, 'correo_institucional', None):
        return perfil.correo_institucional
    return None


def enviar_confirmacion(reserva):
    try:
        destinatario = _get_user_email(reserva.usuario)
        asunto = 'Confirmación de Reserva - SIGRES'
        mensaje = (
            f"Tu reserva ha sido confirmada.\n\n"
            f"Código: R-{reserva.id:05d}\n"
            f"Sala: {reserva.sala}\n"
            f"Fecha: {reserva.fecha} {reserva.hora_inicio}-{reserva.hora_fin}\n"
            f"Propósito: {reserva.proposito}\n"
        )
        if destinatario:
            send_mail(asunto, mensaje, settings.DEFAULT_FROM_EMAIL, [destinatario], fail_silently=True)
        logger.info("Notificación de confirmación enviada para reserva %s", reserva.id)
    except Exception as e:
        logger.warning("Fallo al enviar confirmación de reserva %s: %s", reserva.id, str(e))


def enviar_cancelacion(reserva):
    try:
        destinatario = _get_user_email(reserva.usuario)
        asunto = 'Cancelación de Reserva - SIGRES'
        mensaje = (
            f"Tu reserva ha sido cancelada.\n\n"
            f"Código: R-{reserva.id:05d}\n"
            f"Sala: {reserva.sala}\n"
            f"Fecha: {reserva.fecha} {reserva.hora_inicio}-{reserva.hora_fin}\n"
            f"Motivo: {reserva.motivo_cancelacion or 'No especificado'}\n"
        )
        if destinatario:
            send_mail(asunto, mensaje, settings.DEFAULT_FROM_EMAIL, [destinatario], fail_silently=True)
        logger.info("Notificación de cancelación enviada para reserva %s", reserva.id)
    except Exception as e:
        logger.warning("Fallo al enviar cancelación de reserva %s: %s", reserva.id, str(e))


def enviar_recordatorio(reserva, forzar=False):
    try:
        destinatario = _get_user_email(reserva.usuario)
        asunto = 'Recordatorio de Reserva - SIGRES'
        mensaje = (
            f"Tu reserva inicia pronto.\n\n"
            f"Código: R-{reserva.id:05d}\n"
            f"Sala: {reserva.sala}\n"
            f"Fecha: {reserva.fecha} {reserva.hora_inicio}-{reserva.hora_fin}\n"
        )
        if destinatario:
            send_mail(asunto, mensaje, settings.DEFAULT_FROM_EMAIL, [destinatario], fail_silently=True)
        logger.info("Notificación de recordatorio enviada para reserva %s", reserva.id)
        if forzar or not reserva.recordatorio_enviado:
            try:
                from django.utils import timezone
                reserva.recordatorio_enviado = True
                reserva.save(update_fields=['recordatorio_enviado'])
            except Exception:
                pass
    except Exception as e:
        logger.warning("Fallo al enviar recordatorio de reserva %s: %s", reserva.id, str(e))
