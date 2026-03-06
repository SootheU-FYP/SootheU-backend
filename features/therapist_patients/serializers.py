from rest_framework import serializers


class PatientBannerSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    appointment_status = serializers.CharField()
    active_status = serializers.CharField()
    schedule_time = serializers.DateTimeField(allow_null=True)


class PatientDetailSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    reason_for_appointment = serializers.CharField(allow_blank=True)
    issues_description = serializers.CharField(allow_blank=True)
    number_of_appointments_with_therapist = serializers.IntegerField()

