from features.appointment_sessions.models import AppointmentSession
from features.appointment_sessions.services.jitsi_services import JitsiService


class SessionServices:

    @staticmethod
    def create_session_for_appointment(appointment):

        data = JitsiService.create_meeting(appointment)

        session = AppointmentSession.objects.create(
            appointment=appointment,
            session_url=data["meeting_link"],
            scheduled_start=appointment.scheduled_start,
            scheduled_end=appointment.scheduled_end
        )

        return session