from __future__ import annotations

import logging

try:
    from celery import shared_task
except Exception:  # pragma: no cover
    shared_task = None  # type: ignore

logger = logging.getLogger(__name__)

try:
    from asgiref.sync import async_to_sync
    from channels.layers import get_channel_layer
except Exception:  # pragma: no cover
    async_to_sync = None
    get_channel_layer = None


def publish_conversation_event(*, conversation_id: int, payload: dict) -> None:
    """
    Broadcast message events to a conversation websocket group.
    """
    if not async_to_sync or not get_channel_layer:
        return
    channel_layer = get_channel_layer()
    if channel_layer is None:
        return
    async_to_sync(channel_layer.group_send)(
        f"conversation_{conversation_id}",
        {
            "type": "chat.event",
            "payload": payload,
        },
    )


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

