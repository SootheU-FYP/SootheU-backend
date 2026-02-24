from django.db import models

class Slot(models.Model):
    start_time = models.DateTimeField()
    month = models.IntegerField() #1-12
    week_day = models.IntegerField() #0 =Sunday, 6 = Saturday
    duration = models.IntegerField() #duration in minutes
    is_booked = models.BooleanField(default=False)

    def __str__(self):
        return f"In {self.month}, Slot {self.id} on {self.week_day} at {self.start_time} for {self.duration} minutes"