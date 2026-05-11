from rest_framework import serializers


class PatientBannerSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    latest_appointment_status = serializers.CharField(allow_null=True)
    active_status = serializers.CharField()
    last_appointment_time = serializers.DateTimeField(allow_null=True)
    total_appointments = serializers.IntegerField()


class PatientSummarySerializer(serializers.Serializer):
    total_appointments = serializers.IntegerField()
    first_appointment_date = serializers.DateTimeField(allow_null=True)
    last_appointment_date = serializers.DateTimeField(allow_null=True)


class LatestIntakeFormSerializer(serializers.Serializer):
    reasons = serializers.ListField(child=serializers.CharField(), allow_empty=True)
    other_reason = serializers.CharField(allow_null=True, allow_blank=True)
    description = serializers.CharField(allow_null=True, allow_blank=True)
    emotional_state = serializers.CharField(allow_null=True, allow_blank=True)
    session_style = serializers.CharField(allow_null=True, allow_blank=True)
    consent = serializers.BooleanField()
    submitted_at = serializers.DateTimeField()


class LatestAppointmentSerializer(serializers.Serializer):
    status = serializers.CharField()
    scheduled_start = serializers.DateTimeField()
    scheduled_end = serializers.DateTimeField()


class PatientDetailSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    email = serializers.EmailField()
    summary = PatientSummarySerializer()
    latest_intake_form = LatestIntakeFormSerializer(allow_null=True)
    latest_appointment = LatestAppointmentSerializer()

