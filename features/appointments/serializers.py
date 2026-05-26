from rest_framework import serializers
from .models import Appointment, ChangeRequest
from features.slots.serializers import SlotSerializer
from features.intake_forms.serializers import IntakeFormSerializer
from features.payments.models import Payment
from features.payments.serializers import PaymentSerializer

class ReserveAppointmentSerializer(serializers.Serializer):
    therapist_id = serializers.IntegerField()
    slot_id = serializers.IntegerField()


class AppointmentSerializer(serializers.ModelSerializer):
    slot = SlotSerializer(read_only=True)
    intake_form = IntakeFormSerializer(read_only=True)
    latest_payment = serializers.SerializerMethodField()

    therapist_name = serializers.SerializerMethodField()
    therapist_specialities = serializers.SerializerMethodField()
    appointment_session_id = serializers.SerializerMethodField()

    change_requests = serializers.SerializerMethodField()


    class Meta:
        model = Appointment
        exclude = ("created_at", "updated_at", "client")

    def get_latest_payment(self, obj):
        payment = Payment.objects.filter(
            appointment=obj
        ).order_by("-created_at").first()

        if not payment:
            return None

        return PaymentSerializer(payment).data

    def get_therapist_name(self, obj):
        return getattr(
            obj.therapist.user,
            "name",
            obj.therapist.user.email
        )

    def get_therapist_specialities(self, obj):
        return list(
            obj.therapist.specialities.values_list(
                "name",
                flat=True
            )
        )

    def get_appointment_session_id(self, obj):
        if hasattr(obj, "appointment_session"):
            return obj.appointment_session.id
        return None
    
    def get_change_requests(self, obj):
        qs = obj.change_requests.all().order_by("-submitted_at")
        return ChangeRequestSerializer(qs, many=True).data
    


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
    new_slot_id = serializers.IntegerField()

class RescheduleConfirmSerializer(serializers.Serializer):
    change_request_id = serializers.IntegerField()
    reason = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    details = serializers.CharField(required=False, allow_null=True, allow_blank=True)

class CancelAppointmentSerializer(serializers.Serializer):
    reason = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    details = serializers.CharField(required=False, allow_null=True, allow_blank=True)


class ChangeRequestSerializer(serializers.ModelSerializer):
    proposed_slot = SlotSerializer(read_only=True)

    class Meta:
        model = ChangeRequest
        fields = [
            "id",
            "mode",
            "status",
            "reason",
            "details",
            "initiator_type",
            "submitted_at",
            "processed_at",
            "proposed_slot",
        ]