# features/payments/serializers.py
from rest_framework import serializers

class CreatePaymentIntentSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    payment_method_id = serializers.CharField(max_length=255, required=False)