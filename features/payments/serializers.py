from rest_framework import serializers
from .models import Payment

class CreatePaymentIntentSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    payment_method_id = serializers.CharField(max_length=255, required=False)

class PaymentSerializer(serializers.ModelSerializer):
    amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    class Meta:
        model = Payment
        fields = [
            "id",
            "amount",
            "currency",
            "status",
            #"stripe_payment_intent_id",
            #"stripe_charge_id",
        ]
        read_only_fields = fields