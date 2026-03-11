from rest_framework import serializers
from .models import CopingMechanism


class CopingMechanismSerializer(serializers.ModelSerializer):

    class Meta:
        model = CopingMechanism
        fields = [
            "id",
            "category",
            "label",
            "duration_sec",
            "animation",
            "text",
            "created_at",
            "updated_at",
        ]

    def validate_duration_sec(self, value):
        if value <= 0:
            raise serializers.ValidationError("duration sec must be a positive integer.")
        return value