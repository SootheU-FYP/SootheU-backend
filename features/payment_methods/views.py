from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .serializers import AddPaymentMethodSerializer, PaymentMethodSerializer
from .services import PaymentMethodService


class AddPaymentMethodView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = AddPaymentMethodSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        client = request.user.client_profile
        pm = PaymentMethodService.add_payment_method(
            client=client,
            stripe_payment_method_id=serializer.validated_data["stripe_payment_method_id"],
            set_default=serializer.validated_data.get("set_default", False),
        )

        return Response(PaymentMethodSerializer(pm).data, status=status.HTTP_201_CREATED)
