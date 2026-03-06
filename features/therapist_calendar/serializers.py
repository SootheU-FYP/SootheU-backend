from rest_framework import serializers


class MonthlyAggregationPointSerializer(serializers.Serializer):
    day = serializers.DateField()
    count = serializers.IntegerField()


class CalendarAppointmentSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    patient_name = serializers.CharField()
    issues_preview = serializers.CharField(allow_blank=True)
    fee_submitted = serializers.BooleanField()
    start_time = serializers.DateTimeField()
    end_time = serializers.DateTimeField()
    status = serializers.CharField()

