from rest_framework import serializers
from .models import Appointment
from features.slots.serializers import SlotSerializer
from features.intake_forms.serializers import IntakeFormSerializer

class ReserveAppointmentSerializer(serializers.Serializer):
    therapist_id = serializers.UUIDField()
    slot_id = serializers.UUIDField()


class AppointmentSerializer(serializers.ModelSerializer):
    slot = SlotSerializer(read_only=True)
    intake_form = IntakeFormSerializer(read_only=True)  # OneToOneField, will be None if not submitted

    class Meta:
        model = Appointment
        fields = "__all__"
        read_only_fields = (
            "id",
            "client",
            "therapist",
            "slot",
            "scheduled_start",
            "scheduled_end",
            "status",
            "expires_at",
            "created_at",
            "updated_at",
        )