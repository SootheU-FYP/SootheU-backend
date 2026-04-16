from __future__ import annotations

import logging

try:
    from celery import shared_task
except Exception:  # pragma: no cover
    shared_task = None  # type: ignore

logger = logging.getLogger(__name__)


if shared_task:

    @shared_task
    def send_appointment_message_reminder(appointment_id: int) -> None:
        """
        Placeholder task to send reminder/notification about an upcoming appointment.
        Implementation can be extended to deliver emails, push notifications, etc.
        """

        from features.appointments.models import Appointment

        try:
            appt = Appointment.objects.select_related("therapist", "client").get(id=appointment_id)
        except Appointment.DoesNotExist:
            logger.warning("Appointment %s not found for reminder", appointment_id)
            return

        logger.info(
            "Reminder task executed for appointment %s (therapist=%s, client=%s)",
            appointment_id,
            appt.therapist_id,
            appt.client_id,
        )

