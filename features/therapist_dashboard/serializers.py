from rest_framework import serializers


class VisitsTodaySerializer(serializers.Serializer):
    visits_today = serializers.IntegerField()


class PatientStatsSerializer(serializers.Serializer):
    total_patients = serializers.IntegerField()
    patients_seen_today = serializers.IntegerField()
    upcoming_patients_today = serializers.IntegerField()


class RevenuePointSerializer(serializers.Serializer):
    period = serializers.DateTimeField()
    total_revenue = serializers.DecimalField(max_digits=12, decimal_places=2)
    platform_share = serializers.DecimalField(max_digits=12, decimal_places=2)
    therapist_share = serializers.DecimalField(max_digits=12, decimal_places=2)


class AppointmentSummarySerializer(serializers.Serializer):
    scheduled = serializers.IntegerField()
    completed = serializers.IntegerField()
    cancelled = serializers.IntegerField()

