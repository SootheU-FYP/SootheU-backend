from django.db import models

class AppointmentSession(models.Model):

    class SessionStatus(models.TextChoices):
        SCHEDULED = "SCHEDULED"
        LIVE = "LIVE"
        COMPLETED = "COMPLETED"
        CANCELLED = "CANCELLED"

    appointment = models.OneToOneField(
        "appointments.Appointment",
        on_delete=models.CASCADE,
        related_name="appointment_session"
    )

    session_url = models.URLField()

    google_event_id = models.CharField(max_length=255, null=True, blank=True)
    
    scheduled_start = models.DateTimeField()
    scheduled_end = models.DateTimeField()

    actual_start = models.DateTimeField(null=True, blank=True)
    actual_end = models.DateTimeField(null=True, blank=True)

    status = models.CharField(
        max_length=20,
        choices=SessionStatus.choices,
        default=SessionStatus.SCHEDULED
    )

    created_at = models.DateTimeField(auto_now_add=True)