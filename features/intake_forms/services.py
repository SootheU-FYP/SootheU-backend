from django.db import IntegrityError, transaction
from rest_framework.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404

from features.appointments.models import Appointment
from .models import IntakeForm


class IntakeFormService:

    @staticmethod
    @transaction.atomic
    def create_intake_form(appointment_id: str, data: dict) -> IntakeForm:
        # Validate appointment existence
        appointment = get_object_or_404(Appointment, appointment_id=appointment_id)

        ''' Adding it after Alishba adds authentication
        # Authorization check
        if appointment.client != user:
            raise PermissionDenied("You are not allowed to submit intake for this appointment.")
        '''
        # Status validation
        if appointment.status not in [
            Appointment.AppointmentStatus.PENDING,
            Appointment.AppointmentStatus.CONFIRMED,
        ]:
            raise ValidationError("Cannot submit intake form for this appointment status.")


        # Enforce consent
        if not data.get("consent", False):
            raise ValidationError("Consent must be accepted before submission.")

        try:
            intake_form = IntakeForm.objects.create(
                appointment=appointment,
                reasons=data.get("reasons", []),
                other_reason=data.get("other_reason"),
                description=data.get("description"),
                emotional_state=data.get("emotional_state"),
                session_style=data.get("session_style"),
                consent=True,
            )
        except IntegrityError:
            raise ValidationError("Intake form already submitted for this appointment.")

        return intake_form

    @staticmethod
    def get_intake_form_by_appointment(appointment_id: str) -> IntakeForm:
        appointment = get_object_or_404(Appointment, appointment_id=appointment_id)

        ''' Adding it after Alishba adds authentication
        # Authorization check
        if appointment.client != user and appointment.therapist.user != user:
            raise PermissionDenied("You are not allowed to view this intake form.")
        '''
        
        try:
            return appointment.intake_form
        except IntakeForm.DoesNotExist:
            raise ValidationError("No intake form found for this appointment.")