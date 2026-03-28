from features.appointment_sessions.models import AppointmentSession
from features.appointment_sessions.services.google_meet_services import GoogleMeetService
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)
class SessionServices:

    @staticmethod
    def create_session_for_appointment(appointment):

        try:
            data = GoogleMeetService.create_meeting(appointment)
        except Exception as e:
            logger.exception("Meeting creation failed")

            data = {
                "meeting_link": None,
                "event_id": None
            }

        session = AppointmentSession.objects.create(
            appointment=appointment,
            session_url=data["meeting_link"],
            google_event_id=data["event_id"],
            scheduled_start=appointment.scheduled_start,
            scheduled_end=appointment.scheduled_end
        )

        return session