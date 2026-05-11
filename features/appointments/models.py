from django.db import models
from features.therapists.models import TherapistProfile
from features.clients.models import Client
from features.slots.models import Slot
from django.conf import settings

# Create your models here.
class Appointment(models.Model):
    class AppointmentStatus(models.TextChoices):
        RESERVED = "RESERVED", "Slot Reserved"
        INTAKE_COMPLETED = "INTAKE_COMPLETED", "Intake Completed"
        PAYMENT_PENDING = "PAYMENT_PENDING", "Payment Pending"
        SCHEDULED = "SCHEDULED", "Scheduled"
        COMPLETED = "COMPLETED", "Completed"
        NO_SHOW = "NO_SHOW", "No Show"
        RESCHEDULED = "RESCHEDULED", "Rescheduled"
        CANCELLED = "CANCELLED", "Cancelled"
        EXPIRED = "EXPIRED", "Expired"
    
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='appointments')
    therapist = models.ForeignKey(TherapistProfile, on_delete=models.CASCADE, related_name='appointments')
    slot = models.ForeignKey(Slot, on_delete=models.PROTECT, related_name='appointments')
    scheduled_start = models.DateTimeField()
    scheduled_end = models.DateTimeField()
    fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(max_length=20, choices=AppointmentStatus.choices, default=AppointmentStatus.RESERVED)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["expires_at"]),
            models.Index(fields=["status"]),
        ]
    def __str__(self):
        return f"Appointment {self.id} - {self.client.user.email} with {self.therapist.user.email} at {self.scheduled_start}"
    

class ChangeMode(models.TextChoices):
    RESCHEDULE = "RESCHEDULE", "Reschedule"
    CANCEL = "CANCEL", "Cancel"

class InitiatorType(models.TextChoices):
    CLIENT = "CLIENT", "Client"
    THERAPIST = "THERAPIST", "Therapist"

class ChangeRequest(models.Model):
    
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE, related_name="change_requests")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="change_requests"
    )
    initiator_type = models.CharField(
        max_length=20,
        choices=InitiatorType.choices,
        default=InitiatorType.CLIENT
    )
    mode = models.CharField(
        max_length=20,
        choices=ChangeMode.choices,
    )
    reason = models.CharField(max_length=255, blank=True, null=True)
    details = models.TextField(blank=True, null=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(blank=True, null=True)
    proposed_slot = models.ForeignKey(Slot, on_delete=models.PROTECT, related_name='change_requests', null=True, blank=True)

    status = models.CharField(
        max_length=20,
        choices=[("PENDING", "Pending"), ("APPROVED", "Approved"), ("REJECTED", "Rejected")],
        default="PENDING"
    )
