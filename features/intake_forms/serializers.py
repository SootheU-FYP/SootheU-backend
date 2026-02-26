from rest_framework import serializers
from .models import IntakeForm

class IntakeFormSerializer(serializers.ModelSerializer):

    class Meta:
        model = IntakeForm
        fields = [
            "id",
            "reasons",
            "other_reason",
            "description",
            "emotional_state",
            "session_style",
            "consent",
            "submitted_at",
        ]
        read_only_fields = ["id", "submitted_at"]
        extra_kwargs = {
            "appointment": {"write_only": True}
        }

    def validate_reasons(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError("Reasons must be a list.")
        return value

    def validate(self, attrs):
        if not attrs.get("consent"):
            raise serializers.ValidationError(
                {"consent": "Consent must be accepted before submission."}
            )
        return attrs