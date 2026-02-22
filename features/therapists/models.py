from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError

class Therapist(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="therapist_profile"
    )

    education = models.JSONField(default=list) #JSONField is used for lists of strings
    location = models.CharField(max_length=255)
    specialization = models.CharField(max_length=255)
    experience = models.JSONField(default=list)
    services = models.JSONField(default=list)
    languages = models.JSONField(default=list)
    hourly_rate = models.DecimalField(max_digits=8, decimal_places=2, default=0.0)
    # add it later when slot model is made: availability = models.ManyToManyField(Slot, blank=True)
    is_verified = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        # Ensure only users with THERAPIST role can have a Therapist profile.
        if self.user.role != self.user.Role.THERAPIST:
            raise ValidationError("Only users with THERAPIST role can have a Therapist profile.")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Therapist Profile - {self.user.email} - {self.specialization}"