from django.db import models

from features.clients.models import Client
from features.appointments.models import Appointment

class Payment(models.Model):

    class Status(models.TextChoices):
        INITIATED = "INITIATED"
        SUCCEEDED = "SUCCEEDED"
        PROCESSING = "PROCESSING"
        FAILED = "FAILED"
        REFUNDED = "REFUNDED"

    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE, related_name='payment')
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='payment')

    stripe_payment_intent_id = models.CharField(max_length=255) # This is the ID of the PaymentIntent created in Stripe
    stripe_charge_id = models.CharField(max_length=255, null=True, blank=True) # This is the ID of the Charge created in Stripe, which may be null if the payment is still processing or failed

    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default="usd")

    status = models.CharField(max_length=20, choices=Status.choices)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment {self.id} for Appointment {self.appointment.id} - {self.status}"