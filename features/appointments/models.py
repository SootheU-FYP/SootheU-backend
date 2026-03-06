from django.db import models
from features.users.models import User
from features.therapists.models import TherapistProfile
from features.slots.models import Slot

# Create your models here.
class Appointment(models.Model):
    class AppointmentStatus(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        SCHEDULED = 'SCHEDULED', 'Scheduled'
        COMPLETED = 'COMPLETED', 'Completed'
        CANCELLED = 'CANCELLED', 'Cancelled'
    
    client = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='appointments', limit_choices_to={'role': User.Role.CLIENT}
    )
    therapist = models.ForeignKey(TherapistProfile, on_delete=models.CASCADE, related_name='appointments')
    slot = models.ForeignKey(Slot, on_delete=models.PROTECT, related_name='appointments')
    scheduled_start = models.DateTimeField()
    scheduled_end = models.DateTimeField()
    status = models.CharField(max_length=20, choices=AppointmentStatus.choices, default=AppointmentStatus.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Appointment {self.id} - {self.client.email} with {self.therapist.user.email} at {self.scheduled_start}"