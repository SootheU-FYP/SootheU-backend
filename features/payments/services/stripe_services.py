import stripe
from django.conf import settings

stripe.api_key = settings.STRIPE_SECRET_KEY


class StripeService:

    @staticmethod
    def create_customer(client):
        customer = stripe.Customer.create(
            email=client.user.email,
            metadata={"client_id": str(client.id)}
        )
        return customer.id
    
    @staticmethod
    def attach_payment_method(customer_id, payment_method_id):
        stripe.PaymentMethod.attach(payment_method_id, customer=customer_id)

    @staticmethod
    def retrieve_payment_method(payment_method_id):
        return stripe.PaymentMethod.retrieve(payment_method_id)

    @staticmethod
    def detach_payment_method(payment_method_id):
        return stripe.PaymentMethod.detach(payment_method_id)
    
    @staticmethod
    def create_payment_intent(client, appointment, amount, currency="usd"):
        intent = stripe.PaymentIntent.create(
            amount=int(amount * 100),  # convert to cents
            currency=currency,
            customer=client.stripe_customer_id,
            payment_method_types=["card"],
            metadata={
                "appointment_id": str(appointment.id),
                "client_id": str(client.id)
            }
        )
        return intent

    