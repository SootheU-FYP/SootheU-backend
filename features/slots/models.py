from django.db import models
from therapists.models import Therapist

class Slot(models.Model):
    therapist = models.ForeignKey(Therapist, on_delete=models.CASCADE, related_name='slots')
    start_time = models.DateTimeField() # Can be used to determine the month and week_day as well
    duration = models.IntegerField() #duration in minutes
    is_booked = models.BooleanField(default=False)

    def __str__(self):
        return f"In Slot {self.id} on {self.start_time.strftime('%A')} at {self.start_time.time()} for {self.duration} minutes"