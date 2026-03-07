import logging
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
import stripe

from features.payments.services.stripe_services import StripeService
from features.payments.services.webhook_services import StripeWebhookService
from features.payments.services.payment_services import PaymentService

logger = logging.getLogger(__name__)


class CreatePaymentIntentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, appointment_id):

        result = PaymentService.create_payment_intent(
            user=request.user,
            appointment_id=appointment_id,
            amount=request.data.get("amount"),
            payment_method_id=request.data.get("payment_method_id")
        )

        return Response(result, status=status.HTTP_201_CREATED)



class StripeWebhookView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = []

    def post(self, request):

        payload = request.body
        sig_header = request.META.get("HTTP_STRIPE_SIGNATURE", "")

        try:
            event = StripeService.construct_event(payload, sig_header)

        except stripe.error.SignatureVerificationError:
            logger.exception("Invalid Stripe webhook signature.")
            return Response(status=status.HTTP_400_BAD_REQUEST)

        try:
            StripeWebhookService.handle_event(event)

        except Exception:
            logger.exception("Error handling webhook")
            return Response(status=status.HTTP_200_OK) # return 200 to prevent repeated floods? Stripe retries on non-2xx, but we log and let it retry.

        return Response(status=status.HTTP_200_OK)
    