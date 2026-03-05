from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
import stripe

from .models import PaymentMethod
from features.payments.services.stripe_services import StripeService


class AddPaymentMethodView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        client = request.user.client_profile
        payment_method_id = request.data.get("payment_method_id")

        # Create Stripe customer if not exists
        if not client.stripe_customer_id:
            stripe_customer_id = StripeService.create_customer(client)
            client.stripe_customer_id = stripe_customer_id
            client.save()

        # Attach card to Stripe customer
        StripeService.attach_payment_method(
            client.stripe_customer_id,
            payment_method_id
        )

        # Retrieve card details from Stripe
        stripe_pm = stripe.PaymentMethod.retrieve(payment_method_id)

        # Save in DB
        PaymentMethod.objects.create(
            client=client,
            stripe_payment_method_id=payment_method_id,
            brand=stripe_pm.card.brand,
            last4=stripe_pm.card.last4,
            exp_month=stripe_pm.card.exp_month,
            exp_year=stripe_pm.card.exp_year,
        )

        return Response({"message": "Card added successfully"})