from django.db import models
from features.therapists.models import TherapistProfile

class Slot(models.Model):
    therapist = models.ForeignKey(TherapistProfile, on_delete=models.CASCADE, related_name='slots')
    start_time = models.DateTimeField(db_index=True) # Can be used to determine the month and week_day as well
    duration = models.PositiveIntegerField() #duration in minutes
    is_booked = models.BooleanField(default=False)

    class Meta:
        ordering = ['start_time'] # Default ordering by start_time for easier retrieval of upcoming slots
        constraints = [ 
            models.UniqueConstraint(fields=['therapist', 'start_time'], name='unique_slot_per_therapist'), # Ensure a therapist cannot have two slots at the same time
        ]
        indexes = [
            models.Index(fields=['therapist','is_booked', 'start_time']), # Index for faster retrieval
        ]

    def __str__(self):
        return f"{self.therapist.user.email} - {self.start_time} ({self.duration} min)"