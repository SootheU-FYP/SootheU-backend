import stripe
import logging
from django.conf import settings

logger = logging.getLogger(__name__)
stripe.api_key = settings.STRIPE_SECRET_KEY


class StripeService:
    @staticmethod
    def create_customer(client):
        # client is Client model instance with client.user.email
        customer = stripe.Customer.create(
            email=client.user.email,
            metadata={"client_id": str(client.id)}
        )
        return customer["id"]

    @staticmethod
    def attach_payment_method(customer_id, payment_method_id):
        return stripe.PaymentMethod.attach(payment_method_id, customer=customer_id)

    @staticmethod
    def retrieve_payment_method(payment_method_id):
        return stripe.PaymentMethod.retrieve(payment_method_id)

    @staticmethod
    def detach_payment_method(payment_method_id):
        return stripe.PaymentMethod.detach(payment_method_id)

    @staticmethod
    def create_payment_intent(client, appointment, amount, currency="usd", idempotency_key=None, payment_method=None, off_session=False):
        """
        Create a PaymentIntent on Stripe.
        - amount: decimal in major units (e.g., 50.00)
        - idempotency_key is an optional string to avoid duplicate intents
        - payment_method is an optional payment_method id to attach directly
        """
        kwargs = {
            "amount": int(amount * 100),  # cents
            "currency": currency,
            "customer": client.stripe_customer_id,
            "payment_method_types": ["card"], # prevents stripe from assuming redirect flows. We only support card payments for now.
            "metadata": {
                "appointment_id": str(appointment.id),
                "client_id": str(client.id),
            },
        }

        if payment_method:
            kwargs["payment_method"] = payment_method
            kwargs["confirm"] = True # attempt to confirm immediately if payment method provided
            if off_session: # off_session parameter allows server-side charge of saved cards; set to True only when you intend an off-session charge.
                kwargs["off_session"] = True

        # Support idempotency for safe retries
        if idempotency_key:
            idempotency_key = str(idempotency_key)

        if idempotency_key:
            return stripe.PaymentIntent.create(**kwargs, idempotency_key=idempotency_key)
        return stripe.PaymentIntent.create(**kwargs)

    @staticmethod
    def construct_event(payload, sig_header):
        """
        Verify webhook signature. Raises stripe.error.SignatureVerificationError if invalid.
        """
        return stripe.Webhook.construct_event(
            payload=payload,
            sig_header=sig_header,
            secret=settings.STRIPE_WEBHOOK_SECRET
        )
    
    @staticmethod
    def retrieve_payment_intent(payment_intent_id):
        return stripe.PaymentIntent.retrieve(payment_intent_id)
    
    @staticmethod
    def refund_payment_intent(payment_intent_id, amount=None):
        """
        Refund a Stripe payment intent.
        If amount is None → full refund.
        If amount is provided → partial refund.
        """
        try:
            refund_data = {
                "payment_intent": payment_intent_id
            }

            # Optional partial refund
            if amount:
                refund_data["amount"] = int(amount * 100)

            refund = stripe.Refund.create(**refund_data)

            return refund

        except stripe.error.StripeError as e:
            logger.exception("Stripe refund error: %s", str(e))
            raise