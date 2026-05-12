from django.db import IntegrityError, transaction
from rest_framework.exceptions import ValidationError

from features.appointments.models import Appointment
from features.users.models import User
from .models import IntakeForm, OnboardingQuestionnaire


class IntakeFormService:

    @staticmethod
    @transaction.atomic
    def create_or_update_intake_form(appointment: Appointment, data: dict) -> IntakeForm:

        if not data.get("consent"):
            raise ValidationError("Consent required.")
        
        # Use update_or_create to handle both creation and updates in a single atomic operation
        intake_form, _ = IntakeForm.objects.update_or_create(
            appointment=appointment,
            defaults=data
        )
        
        return intake_form

    @staticmethod
    def get_intake_form_by_appointment(appointment_id: str) -> IntakeForm:
        try:
            return IntakeForm.objects.get(appointment_id=appointment_id)
        except IntakeForm.DoesNotExist:
            raise ValidationError("No intake form found for this appointment.")


class OnboardingQuestionnaireService:

    @staticmethod
    @transaction.atomic
    def create_or_update_questionnaire(user, data: dict) -> OnboardingQuestionnaire:
        if user.role != User.Role.CLIENT:
            return None

        questionnaire, _ = OnboardingQuestionnaire.objects.update_or_create(
            user=user,
            defaults=data,
        )
        return questionnaire

    @staticmethod
    def get_questionnaire_for_user(user):
        if user.role != User.Role.CLIENT:
            return None

        try:
            return OnboardingQuestionnaire.objects.get(user=user)
        except OnboardingQuestionnaire.DoesNotExist:
            return None