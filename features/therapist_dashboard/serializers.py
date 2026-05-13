# from rest_framework import serializers


# class VisitsTodaySerializer(serializers.Serializer):
#     visits_today = serializers.IntegerField()


# class PatientStatsSerializer(serializers.Serializer):
#     total_patients = serializers.IntegerField()
#     patients_seen_today = serializers.IntegerField()
#     upcoming_patients_today = serializers.IntegerField()


# class RevenuePointSerializer(serializers.Serializer):
#     period = serializers.DateTimeField()
#     total_revenue = serializers.DecimalField(max_digits=12, decimal_places=2)
#     platform_share = serializers.DecimalField(max_digits=12, decimal_places=2)
#     therapist_share = serializers.DecimalField(max_digits=12, decimal_places=2)


# class AppointmentSummarySerializer(serializers.Serializer):
#     scheduled = serializers.IntegerField()
#     completed = serializers.IntegerField()
#     cancelled = serializers.IntegerField()

from rest_framework import serializers


class DashboardStatsSerializer(serializers.Serializer):
    today_total = serializers.IntegerField()
    scheduled = serializers.IntegerField()
    completed = serializers.IntegerField()
    cancelled = serializers.IntegerField()
    expired = serializers.IntegerField()
    no_show = serializers.IntegerField()

    today_revenue = serializers.DecimalField(max_digits=12, decimal_places=2)

    new_patients_today = serializers.IntegerField()
    returning_patients_today = serializers.IntegerField()


class UpcomingAppointmentSerializer(serializers.Serializer):
    appointment_id = serializers.IntegerField()
    client_name = serializers.CharField()
    scheduled_start = serializers.DateTimeField()
    status = serializers.CharField()


class DashboardOverviewSerializer(serializers.Serializer):
    stats = DashboardStatsSerializer()
    upcoming_today = UpcomingAppointmentSerializer(many=True)