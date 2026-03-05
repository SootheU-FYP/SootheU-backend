from rest_framework import serializers
from .models import PaymentMethod

class PaymentMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentMethod
        fields = [
            "id",
            "stripe_payment_method_id",
            "brand",
            "last4",
            "exp_month",
            "exp_year",
            "is_default",
            "is_active",
            "created_at",
        ]
        read_only_fields = fields

class AddPaymentMethodSerializer(serializers.Serializer):
    stripe_payment_method_id = serializers.CharField(max_length=255)
    set_default = serializers.BooleanField(default=False)

    def validate_stripe_payment_method_id(self, value):
        # Ensure the Stripe Payment Method ID has a valid prefix
        valid_prefixes = ("pm_", "card_", "src_")
        if not value.startswith(valid_prefixes):
            raise serializers.ValidationError("Invalid Stripe Payment Method ID.")
        return value