from rest_framework import serializers
from .models import IntakeForm, OnboardingQuestionnaire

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


class OnboardingQuestionnaireSerializer(serializers.ModelSerializer):
    class Meta:
        model = OnboardingQuestionnaire
        fields = [
            "id",
            "reasons",
            "sleep_quality",
            "support_types",
            "therapy_experience",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_reasons(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError("Reasons must be a list.")
        return value

    def validate_support_types(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError("Support types must be a list.")
        return value

    def validate(self, attrs):
        reasons = attrs.get("reasons", [])
        support_types = attrs.get("support_types", [])
        if not reasons:
            raise serializers.ValidationError({"reasons": "At least one reason is required."})
        if not support_types:
            raise serializers.ValidationError({"support_types": "At least one support type is required."})
        return attrs