import logging
from django.db import transaction
from django.utils import timezone
from features.payments.models import Payment
from features.appointments.models import Appointment

logger = logging.getLogger(__name__)


class StripeWebhookService:
    @staticmethod
    @transaction.atomic
    def handle_event(event):
        """
        Idempotent handler for Stripe events.
        Supports at minimum:
          - payment_intent.succeeded
          - payment_intent.payment_failed
        """
        event_type = event.get("type")
        data = event.get("data", {}).get("object", {})

        if event_type not in ("payment_intent.succeeded", "payment_intent.payment_failed"):
            logger.info("Ignoring Stripe event type: %s", event_type)
            return

        intent_id = data.get("id")
        if not intent_id:
            logger.error("Webhook missing payment_intent id: %s", data)
            return

        payment = Payment.objects.select_for_update().filter(stripe_payment_intent_id=intent_id).first()
        if not payment:
            logger.warning("Received webhook for unknown payment intent %s", intent_id)
            return

        # idempotency: if already succeeded and event is succeeded => do nothing
        if event_type == "payment_intent.succeeded":
            if payment.status == Payment.Status.SUCCEEDED:
                logger.info("Payment %s already succeeded; ignoring duplicate succeeded webhook.", payment.id)
                return

            # extract a plausible charge id if present
            stripe_charge_id = None
            charges = data.get("charges", {}).get("data", [])
            if charges:
                stripe_charge_id = charges[0].get("id")

            payment.status = Payment.Status.SUCCEEDED
            payment.stripe_charge_id = stripe_charge_id
            payment.save(update_fields=["status", "stripe_charge_id"])

            # update appointment to SCHEDULED if not already
            appointment = payment.appointment
            if appointment.status != Appointment.AppointmentStatus.SCHEDULED:
                appointment.status = Appointment.AppointmentStatus.SCHEDULED
                appointment.save(update_fields=["status"])

            logger.info("Payment %s succeeded and appointment %s scheduled.", payment.id, appointment.id)
            return

        if event_type == "payment_intent.payment_failed":
            # If already failed, ignore
            if payment.status == Payment.Status.FAILED:
                logger.info("Payment %s already marked failed; ignoring duplicate failed webhook.", payment.id)
                return

            payment.status = Payment.Status.FAILED
            payment.save(update_fields=["status"])
            logger.info("Payment %s marked as failed.", payment.id)
            return