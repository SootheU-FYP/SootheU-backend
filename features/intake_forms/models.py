from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from features.appointments.models import Appointment  

class IntakeForm(models.Model):
    appointment = models.OneToOneField(
        Appointment,
        on_delete=models.CASCADE,
        related_name='intake_form'
    )
    reasons = models.JSONField(default=list) 
    other_reason = models.TextField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    emotional_state = models.CharField(max_length=255, blank=True, null=True)
    session_style = models.CharField(max_length=255, blank=True, null=True)
    consent = models.BooleanField(default=False)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Intake Form for Appointment {self.appointment.id} - Submitted at {self.submitted_at}"


class OnboardingQuestionnaire(models.Model):
    class SleepQuality(models.TextChoices):
        EXCELLENT = "excellent", "Excellent"
        GOOD = "good", "Good"
        FAIR = "fair", "Fair"
        POOR = "poor", "Poor"

    class TherapyExperience(models.TextChoices):
        CURRENT = "current", "Yes, currently in therapy"
        PAST = "past", "Yes, in the past"
        NEW = "new", "No, this is new for me"
        CONSIDERING = "considering", "No, but I am considering it"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="onboarding_questionnaire",
    )
    reasons = models.JSONField(default=list)
    sleep_quality = models.CharField(max_length=20, choices=SleepQuality.choices)
    support_types = models.JSONField(default=list)
    therapy_experience = models.CharField(max_length=20, choices=TherapyExperience.choices)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        if self.user.role != self.user.Role.CLIENT:
            raise ValidationError("Onboarding questionnaires are only available for client users.")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Onboarding questionnaire for {self.user.email}"
