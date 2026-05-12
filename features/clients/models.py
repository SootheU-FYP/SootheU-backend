from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError

# ------------------- Client Model -------------------
class Client(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="client_profile"
    )

    emergency_contact_number = models.CharField(max_length=20, blank=True, null=True)

    stripe_customer_id = models.CharField(max_length=255, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    #Note: add payment methods and other client-specific fields as needed
    def clean(self):
        # Ensure only CLIENT role users can have a Client profile.
        if self.user.role != self.user.Role.CLIENT:
            raise ValidationError("Only users with CLIENT role can have a Client profile.")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Client Profile - {self.user.email}"