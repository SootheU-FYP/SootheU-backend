from rest_framework import serializers


class ReportPointSerializer(serializers.Serializer):
    period = serializers.DateTimeField()
    revenue = serializers.DecimalField(max_digits=12, decimal_places=2)
    appointments = serializers.IntegerField()
    completed = serializers.IntegerField()
    cancelled = serializers.IntegerField()
    completion_rate = serializers.FloatField()
    # high_priority = serializers.IntegerField()
    # medium_priority = serializers.IntegerField()
    # low_priority = serializers.IntegerField()
    intakes_submitted = serializers.IntegerField()

