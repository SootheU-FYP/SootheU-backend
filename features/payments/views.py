import json
import logging
from rest_framework.views import APIView, settings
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
            payment_method_id=request.data.get("payment_method_id")
        )

        return Response(result, status=status.HTTP_201_CREATED)


class StripeWebhookView(APIView):

    authentication_classes = []
    permission_classes = []

    def post(self, request):

        payload = request.body
        sig_header = request.META.get("HTTP_STRIPE_SIGNATURE")

        try:
            event = stripe.Webhook.construct_event(
                payload,
                sig_header,
                settings.STRIPE_WEBHOOK_SECRET
            )

        except ValueError:
            return Response({"error": "Invalid payload"}, status=400)

        except stripe.error.SignatureVerificationError:
            return Response({"error": "Invalid signature"}, status=400)

        # IMPORTANT FIX: convert StripeObject → dict-safe access layer
        event_dict = json.loads(payload)

        StripeWebhookService.handle_event(event_dict)

        return Response({"received": True}, status=200)