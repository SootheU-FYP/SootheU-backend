from rest_framework import serializers
from .models import Appointment
from features.slots.serializers import SlotSerializer
from features.intake_forms.serializers import IntakeFormSerializer
from features.payments.models import Payment
from features.payments.serializers import PaymentSerializer

class ReserveAppointmentSerializer(serializers.Serializer):
    therapist_id = serializers.UUIDField()
    slot_id = serializers.UUIDField()


class AppointmentSerializer(serializers.ModelSerializer):
    slot = SlotSerializer(read_only=True)
    intake_form = IntakeFormSerializer(read_only=True)  # OneToOneField, will be None if not submitted
    latest_payment = serializers.SerializerMethodField()

    class Meta:
        model = Appointment
        #fields = "__all__"
        exclude = ("created_at", "updated_at", "client") 
        read_only_fields = (
            "id",
            "client",
            "therapist",
            "slot",
            "scheduled_start",
            "scheduled_end",
            "fee",
            "status",
            "expires_at",
            "created_at",
            "latest_payment"
        )
    def get_latest_payment(self, obj):
        # returns the most recent payment record for this appointment, or None
        payment = Payment.objects.filter(appointment=obj).order_by("-created_at").first()
        if not payment:
            return None
        return PaymentSerializer(payment).data
    


class AppointmentListSerializer(serializers.ModelSerializer):
    therapist_name = serializers.SerializerMethodField()
    scheduled_date = serializers.SerializerMethodField()
    start_time = serializers.SerializerMethodField()
    end_time = serializers.SerializerMethodField()
    fee = serializers.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        model = Appointment
        fields = ["id", "therapist_name", "scheduled_date", "start_time", "end_time", "fee"]

    def get_therapist_name(self, obj):
        return getattr(obj.therapist.user, "name", obj.therapist.user.email)

    def get_scheduled_date(self, obj):
        return obj.scheduled_start.date().isoformat()

    def get_start_time(self, obj):
        return obj.scheduled_start.time().isoformat()

    def get_end_time(self, obj):
        return obj.scheduled_end.time().isoformat()


class RescheduleProposeSerializer(serializers.Serializer):
    new_slot_id = serializers.UUIDField()

class RescheduleConfirmSerializer(serializers.Serializer):
    change_request_id = serializers.UUIDField()
    reason = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    details = serializers.CharField(required=False, allow_null=True, allow_blank=True)

class CancelAppointmentSerializer(serializers.Serializer):
    reason = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    details = serializers.CharField(required=False, allow_null=True, allow_blank=True)
