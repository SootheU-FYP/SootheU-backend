from django.utils import timezone
import logging
import stripe

from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from decimal import Decimal

from features.appointments.models import Appointment
from features.payments.models import Payment
from features.payment_methods.models import PaymentMethod
from features.payments.services.stripe_services import StripeService

logger = logging.getLogger(__name__)


class PaymentService:

    @staticmethod
    def create_payment_intent(user, appointment_id, payment_method_id=None):

        client = user.client_profile

        try:
            appointment = (
                Appointment.objects
                .select_related("client__user")
                .get(id=appointment_id)
            )
        except Appointment.DoesNotExist:
            raise NotFound("Appointment not found.")

        if appointment.client.user != user:
            raise PermissionDenied("You are not the owner of this appointment.")

        allowed_status = [
            Appointment.AppointmentStatus.RESERVED,
            Appointment.AppointmentStatus.INTAKE_COMPLETED,
            Appointment.AppointmentStatus.PAYMENT_PENDING,
        ]

        if appointment.status not in allowed_status:
            raise ValidationError("Appointment cannot be paid in its current state.")

        if appointment.scheduled_start and appointment.scheduled_start < timezone.now():
            raise ValidationError("Cannot pay for an appointment that has already started.")
        
        # prevent duplicate payments
        existing_payment = Payment.objects.filter(
            appointment=appointment,
            status__in=[
                Payment.Status.INITIATED,
                Payment.Status.PROCESSING,
                Payment.Status.SUCCEEDED
            ]
        ).first()

        if existing_payment and existing_payment.stripe_payment_intent_id:

            intent = StripeService.retrieve_payment_intent(
                existing_payment.stripe_payment_intent_id
            )

            return {
                "client_secret": intent.client_secret,
                "payment_id": existing_payment.id
            }
        
        # determine amount
        amount = None

        if hasattr(appointment, "fee") and appointment.fee:
            amount = Decimal(appointment.fee)

        if not amount:
            raise ValidationError({"amount": "Payment amount is required."})

        pm = None

        try:

            if payment_method_id:

                pm = PaymentMethod.objects.filter(
                    id=payment_method_id,
                    client=client,
                    is_active=True
                ).first()

                if not pm:
                    raise NotFound({
                        "payment_method_id": "Payment method not found."
                    })
            # ensure stripe customer exists
            if not client.stripe_customer_id:
                client.stripe_customer_id = StripeService.create_customer(client)
                client.save(update_fields=["stripe_customer_id"])

            # Create payment FIRST
            payment = Payment.objects.create(
                appointment=appointment,
                client=client,
                amount=amount,
                currency="usd",
                status=Payment.Status.INITIATED
            )

            # Create Stripe PaymentIntent AFTER payment row exists
            intent = StripeService.create_payment_intent(
                client=client,
                appointment=appointment,
                amount=amount,
                currency="usd",
                payment_method=pm.stripe_payment_method_id if pm else None,
                idempotency_key=f"appointment-{payment.id}",
                off_session=bool(pm and pm.stripe_payment_method_id),  #if we pass a saved PM, we likely want off_session True

                metadata={
                    "payment_id": str(payment.id),
                    "appointment_id": str(appointment.id),
                }
            )

            payment.stripe_payment_intent_id = intent.id
            payment.status = Payment.Status.PROCESSING

            payment.save(update_fields=[
                "stripe_payment_intent_id",
                "status"
            ])

            appointment.status = Appointment.AppointmentStatus.PAYMENT_PENDING

            appointment.save(update_fields=["status"])

        except stripe.error.CardError as error:
            logger.exception("Stripe card error.")
            raise ValidationError({"detail": str(error)})

        except stripe.InvalidRequestError as error:
            logger.exception(
                "Stripe invalid request while creating PaymentIntent: %s",
                str(error)
            )
            raise ValidationError({
                "detail": "Payment provider rejected the payment request. "
                          + str(error)
            })

        except stripe.error.StripeError:
            logger.exception("Stripe API error.")
            raise ValidationError({
                "detail": "Payment provider error."
            })

        except Exception:
            logger.exception("Unexpected payment creation error.")
            raise ValidationError({
                "detail": "Unexpected server error."
            })

        return {
            "client_secret": intent.client_secret,
            "payment_id": payment.id
        }

    @staticmethod
    def refund_payment_for_appointment(appointment):

        # Finds successful payment
        payment = Payment.objects.filter(
            appointment=appointment,
            status=Payment.Status.SUCCEEDED
        ).first()

        if not payment:
            return None

        try:

            # Calls Stripe refund
            refund = StripeService.refund_payment_intent(
                payment.stripe_payment_intent_id
            )

            # Updates payment status
            payment.status = Payment.Status.REFUNDED
            payment.save(update_fields=["status"])

            # Returns refund result
            return refund

        except Exception as e:

            logger.exception(
                "Refund failed for payment %s: %s",
                getattr(payment, "id", None),
                e
            )

            raise ValidationError("Refund failed: " + str(e))