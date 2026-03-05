from django.db import transaction
from features.payments.models import Payment


class WebhookService:

    @staticmethod
    @transaction.atomic
    def handle_event(event):

        event_type = event["type"]
        intent = event["data"]["object"]

        payment = Payment.objects.filter(
            stripe_payment_intent_id=intent["id"]
        ).first()

        if not payment:
            return

        if event_type == "payment_intent.succeeded":
            if payment.status == Payment.Status.SUCCEEDED:
                return  # idempotency

            payment.status = Payment.Status.SUCCEEDED
            payment.stripe_charge_id = intent.get("latest_charge")
            payment.save()

            payment.appointment.status = "SCHEDULED"
            payment.appointment.save()

        elif event_type == "payment_intent.payment_failed":
            payment.status = Payment.Status.FAILED
            payment.save()