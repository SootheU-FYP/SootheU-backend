import logging
from django.db import transaction
from features.payments.models import Payment
from features.appointments.models import Appointment
from features.appointments.services import AppointmentService

logger = logging.getLogger(__name__)


class StripeWebhookService:

    @staticmethod
    @transaction.atomic
    def handle_event(event):
        """
        Idempotent Stripe webhook handler.
        """

        event_type = event.get("type")
        event_id = event.get("id")
        data = event.get("data", {}).get("object", {})

        logger.info("Processing Stripe event. id=%s type=%s", event_id, event_type)

        # Only process relevant events
        if event_type not in (
            "payment_intent.succeeded",
            "payment_intent.payment_failed",
        ):
            logger.info("Ignoring unsupported Stripe event type: %s", event_type)
            return

        intent_id = data.get("id")

        if not intent_id:
            logger.error("Webhook missing payment_intent id. event=%s", event)
            return

        logger.info("Looking up payment with stripe_payment_intent_id=%s", intent_id)

        payment = (
            Payment.objects
            .select_for_update()
            .filter(stripe_payment_intent_id=intent_id)
            .first()
        )

        if not payment:
            logger.warning(
                "Webhook received for unknown payment_intent_id=%s",
                intent_id
            )
            return

        logger.info("Found payment record id=%s status=%s", payment.id, payment.status)

        # SUCCESS EVENT
        if event_type == "payment_intent.succeeded":

            if payment.status == Payment.Status.SUCCEEDED:
                logger.info(
                    "Payment %s already succeeded. Ignoring duplicate event.",
                    payment.id
                )
                return

            stripe_charge_id = None
            charges = data.get("charges", {}).get("data", [])

            if charges:
                stripe_charge_id = charges[0].get("id")

            payment.status = Payment.Status.SUCCEEDED
            payment.stripe_charge_id = stripe_charge_id

            payment.save(update_fields=["status", "stripe_charge_id"])

            logger.info("Payment %s marked as SUCCEEDED.", payment.id)

            appointment = payment.appointment

            if appointment.status != Appointment.AppointmentStatus.SCHEDULED:
                logger.info(
                    "Scheduling appointment %s after successful payment.",
                    appointment.id
                )
                AppointmentService.handle_payment_success(payment)

            logger.info(
                "Payment %s succeeded and appointment %s scheduled.",
                payment.id,
                appointment.id,
            )

            return

        # FAILURE EVENT
        if event_type == "payment_intent.payment_failed":

            if payment.status == Payment.Status.FAILED:
                logger.info(
                    "Payment %s already marked failed. Ignoring duplicate event.",
                    payment.id
                )
                return

            payment.status = Payment.Status.FAILED
            payment.save(update_fields=["status"])

            logger.info("Payment %s marked as FAILED.", payment.id)

            return