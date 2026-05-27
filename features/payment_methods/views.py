from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import PermissionDenied
import stripe

from .serializers import AddPaymentMethodSerializer, PaymentMethodSerializer
from .services import PaymentMethodService


class AddPaymentMethodView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = AddPaymentMethodSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        pm = PaymentMethodService.add_payment_method(
            user=user,
            stripe_payment_method_id=serializer.validated_data["stripe_payment_method_id"],
            set_default=serializer.validated_data.get("set_default", False),
        )

        return Response(PaymentMethodSerializer(pm).data, status=status.HTTP_201_CREATED)
    
class ListPaymentMethodsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        methods = PaymentMethodService.list_payment_methods(user=user)
        data = PaymentMethodSerializer(methods, many=True).data
        return Response(data)
    

class RemovePaymentMethodView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, method_id):
        user = request.user
        pm = PaymentMethodService.remove_payment_method(user=user, method_id=method_id)
        return Response(PaymentMethodSerializer(pm).data, status=status.HTTP_200_OK)
    

class CreateSetupIntentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        client = user.client_profile

        if not client.stripe_customer_id:
            from features.payments.services.stripe_services import StripeService

            client.stripe_customer_id = StripeService.create_customer(client)
            client.save(update_fields=["stripe_customer_id"])

        intent = stripe.SetupIntent.create(
            customer=client.stripe_customer_id,
            payment_method_types=["card"],
        )

        return Response(
            {
                "client_secret": intent.client_secret
            },
            status=status.HTTP_200_OK
        )