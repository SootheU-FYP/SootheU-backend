from django.db import IntegrityError, transaction
from rest_framework.exceptions import ValidationError

from features.appointments.models import Appointment
from .models import IntakeForm


class IntakeFormService:

    @staticmethod
    @transaction.atomic
    def create_intake_form(appointment: Appointment, data: dict) -> IntakeForm:

        if appointment.status != Appointment.AppointmentStatus.RESERVED:
            raise ValidationError("Intake allowed only for reserved appointments.")

        if not data.get("consent"):
            raise ValidationError("Consent required.")
        
        try:
            # Use get_or_create to ensure only one intake form per appointment, even under concurrent requests
            intake_form, created = IntakeForm.objects.get_or_create(
                appointment=appointment,
                defaults=data
            )
            # If the intake form already exists, we consider it a duplicate submission
            if not created:
                raise ValidationError("Intake already submitted.")

        except IntegrityError:
            # This can happen if two requests try to create an intake form for the same appointment at the same time
            raise ValidationError("A database error occurred. Intake might already exist.")

        return intake_form

    @staticmethod
    def get_intake_form_by_appointment(appointment_id: str) -> IntakeForm:
        try:
            return IntakeForm.objects.get(appointment_id=appointment_id)
        except IntakeForm.DoesNotExist:
            raise ValidationError("No intake form found for this appointment.")