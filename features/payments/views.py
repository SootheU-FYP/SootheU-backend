from .models import Payment
from features.payments.services.stripe_services import StripeService
from features.payments.services.webhook_services import WebhookService

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from features.appointments.models import Appointment
from rest_framework.response import Response
from rest_framework.permissions import AllowAny

class CreatePaymentIntentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, appointment_id):

        client = request.user.client_profile
        appointment = Appointment.objects.get(id=appointment_id)

        amount = 50.00  # replace with appointment price

        intent = StripeService.create_payment_intent(
            client,
            appointment,
            amount
        )

        # Save Payment record
        Payment.objects.create(
            appointment=appointment,
            client=client,
            stripe_payment_intent_id=intent.id,
            amount=amount,
            currency="usd",
            status=Payment.Status.INITIATED
        )

        return Response({
            "client_secret": intent.client_secret
        })
    

class StripeWebhookView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = []

    def post(self, request):
        payload = request.body
        sig_header = request.META.get("HTTP_STRIPE_SIGNATURE")

        event = StripeService.construct_event(payload, sig_header)

        WebhookService.handle_event(event)

        return Response(status=200)