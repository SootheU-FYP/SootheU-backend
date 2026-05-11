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

        try:

            event_type = event["type"]
            event_id = event["id"]
            data = event["data"]["object"]

            logger.info(
                "Processing Stripe event. id=%s type=%s",
                event_id,
                event_type
            )

            if event_type not in (
                "payment_intent.succeeded",
                "payment_intent.payment_failed",
            ):

                logger.info(
                    "Ignoring unsupported Stripe event type: %s",
                    event_type
                )

                return

            metadata = data.get("metadata", {})

            payment_id = metadata.get("payment_id")

            logger.info(
                "Webhook metadata payment_id=%s appointment_id=%s",
                payment_id,
                metadata.get("appointment_id")
            )

            if not payment_id:

                logger.error(
                    "Webhook missing payment_id metadata. event=%s",
                    event
                )

                return

            payment = (
                Payment.objects
                .select_for_update()
                .filter(id=payment_id)
                .first()
            )

            logger.info(
                "Payment lookup result for payment_id=%s result=%s",
                payment_id,
                payment.id if payment else None
            )

            if not payment:

                logger.warning(
                    "Webhook received for unknown payment_id=%s",
                    payment_id
                )

                return

            logger.info(
                "Found payment record id=%s status=%s",
                payment.id,
                payment.status
            )

            # SUCCESS EVENT
            if event_type == "payment_intent.succeeded":

                if payment.status == Payment.Status.SUCCEEDED:

                    logger.info(
                        "Payment %s already succeeded. Ignoring duplicate event.",
                        payment.id
                    )

                    return
                
                # FIX: Use latest_charge or handle nested charges safely
                stripe_charge_id = data.get("latest_charge") 
                
                # Fallback for older API structures if necessary
                if not stripe_charge_id:
                    charges_list = data.get("charges", {}).get("data", []) if data.get("charges") else []
                    if charges_list:
                        stripe_charge_id = charges_list[0].get("id")

                payment.status = Payment.Status.SUCCEEDED
                payment.stripe_charge_id = stripe_charge_id
                
                payment.save(update_fields=[
                    "status",
                    "stripe_charge_id"
                ])

                logger.info(
                    "Payment %s marked as SUCCEEDED.",
                    payment.id
                )

                appointment = payment.appointment

                if appointment.status == Appointment.AppointmentStatus.PAYMENT_PENDING:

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

                logger.info(
                    "Payment %s marked as FAILED.",
                    payment.id
                )

                return

        except Exception as e:

            logger.exception(
                "Stripe webhook processing failed. event_id=%s error=%s",
                event["id"],
                str(e)
            )

            raise
