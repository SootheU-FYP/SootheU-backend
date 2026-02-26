from django.db import models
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