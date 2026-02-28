from django.db import models
from features.users.models import User
from features.therapists.models import Therapist
from features.slots.models import Slot

# Create your models here.
class Appointment(models.Model):
    class AppointmentStatus(models.TextChoices):
        RESERVED = "RESERVED", "Slot Reserved"
        INTAKE_COMPLETED = "INTAKE_COMPLETED", "Intake Completed"
        PAYMENT_PENDING = "PAYMENT_PENDING", "Payment Pending"
        SCHEDULED = "SCHEDULED", "Scheduled"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"
        EXPIRED = "EXPIRED", "Expired"
    
    client = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='appointments', limit_choices_to={'role': User.Role.CLIENT}
    )
    therapist = models.ForeignKey(Therapist, on_delete=models.CASCADE, related_name='appointments')
    slot = models.ForeignKey(Slot, on_delete=models.PROTECT, related_name='appointments')
    scheduled_start = models.DateTimeField()
    scheduled_end = models.DateTimeField()
    status = models.CharField(max_length=20, choices=AppointmentStatus.choices, default=AppointmentStatus.RESERVED)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Appointment {self.id} - {self.client.email} with {self.therapist.user.email} at {self.scheduled_start}"