from features.appointment_sessions.models import AppointmentSession
from features.appointment_sessions.services.jitsi_services import JitsiService
from django.utils import timezone
from datetime import timedelta
from rest_framework.exceptions import PermissionDenied, ValidationError

class SessionServices:

    JOIN_WINDOW_MINUTES = 10  # allow join 10 mins before start

    @staticmethod
    def create_session_for_appointment(appointment):

        meeting_link = JitsiService.create_meeting(appointment)

        session = AppointmentSession.objects.create(
            appointment=appointment,
            session_url=meeting_link,
            scheduled_start=appointment.scheduled_start,
            scheduled_end=appointment.scheduled_end
        )

        return session
    
    @staticmethod
    def can_user_access(session, user):
        appointment = session.appointment

        if user not in [appointment.client.user, appointment.therapist.user]:
            raise PermissionDenied("You are not allowed to access this session.")

    @staticmethod
    def validate_join_time(session):
        now = timezone.now()

        if now < session.scheduled_start - timedelta(minutes=SessionServices.JOIN_WINDOW_MINUTES):
            raise ValidationError("Session cannot be joined yet.")

        if session.status == session.SessionStatus.COMPLETED:
            raise ValidationError("Session already completed.")

        if session.status == session.SessionStatus.CANCELLED:
            raise ValidationError("Session is cancelled.")

    @staticmethod
    def join_session(session, user):
        SessionServices.can_user_access(session, user)
        SessionServices.validate_join_time(session)

        if session.status == session.SessionStatus.SCHEDULED:
            session.status = session.SessionStatus.LIVE
            session.actual_start = timezone.now()
            session.save(update_fields=["status", "actual_start"])

        return {
            "meeting_link": session.session_url,
            "status": session.status
        }

    @staticmethod
    def end_session(session, user):
        from features.appointments.services import AppointmentService
        SessionServices.can_user_access(session, user)

        if session.status != session.SessionStatus.LIVE:
            raise ValidationError("Session is not live.")

        session.status = session.SessionStatus.COMPLETED
        session.actual_end = timezone.now()
        session.save(update_fields=["status", "actual_end"])

        AppointmentService.handle_appointment_completion(session.appointment)

        return session
    
    @staticmethod
    def reschedule_session_for_appointment(appointment):
        try:
            session = AppointmentSession.objects.get(appointment=appointment)

            session.scheduled_start = appointment.scheduled_start
            session.scheduled_end = appointment.scheduled_end
            session.save(update_fields=["scheduled_start", "scheduled_end"])

            return session

        except AppointmentSession.DoesNotExist:
            return AppointmentSession.objects.create(
                appointment=appointment,
                scheduled_start=appointment.scheduled_start,
                scheduled_end=appointment.scheduled_end,
            )
    
    @staticmethod
    def cancel_session(session):
        if session.status in [session.SessionStatus.COMPLETED, session.SessionStatus.CANCELLED]:
            raise ValidationError("Cannot cancel a completed or already cancelled session.")

        session.status = session.SessionStatus.CANCELLED
        session.save(update_fields=["status"])