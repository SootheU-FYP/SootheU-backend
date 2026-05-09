from rest_framework import serializers


class ReportPointSerializer(serializers.Serializer):
    period = serializers.DateTimeField()
    appointments = serializers.IntegerField()
    cancelled_appointments = serializers.IntegerField()
    no_show_appointments = serializers.IntegerField()
    revenue = serializers.DecimalField(max_digits=12, decimal_places=2)
    completed_sessions = serializers.IntegerField()
    completion_rate = serializers.FloatField()
    new_patients = serializers.IntegerField()
    returning_patients = serializers.IntegerField()
    inactive_patients = serializers.IntegerField()
    appointments_growth_pct = serializers.FloatField()
    revenue_growth_pct = serializers.FloatField()
    patients_growth_pct = serializers.FloatField()


class ReportKpisSerializer(serializers.Serializer):
    total_revenue = serializers.DecimalField(max_digits=12, decimal_places=2)
    total_appointments = serializers.IntegerField()
    completion_rate = serializers.FloatField()
    patient_growth_pct = serializers.FloatField()


class GraphNumericPointSerializer(serializers.Serializer):
    period = serializers.DateTimeField()
    value = serializers.FloatField()


class GraphRevenuePointSerializer(serializers.Serializer):
    period = serializers.DateTimeField()
    value = serializers.DecimalField(max_digits=12, decimal_places=2)


class GraphCohortPointSerializer(serializers.Serializer):
    period = serializers.DateTimeField()
    new_patients = serializers.IntegerField()
    returning_patients = serializers.IntegerField()
    inactive_patients = serializers.IntegerField()


class ReportGraphsSerializer(serializers.Serializer):
    appointments_over_time = GraphNumericPointSerializer(many=True)
    revenue_over_time = GraphRevenuePointSerializer(many=True)
    session_completion_over_time = GraphNumericPointSerializer(many=True)
    patient_cohort_distribution = GraphCohortPointSerializer(many=True)


class ReportResponseSerializer(serializers.Serializer):
    group_by = serializers.CharField()
    points = ReportPointSerializer(many=True)
    kpis = ReportKpisSerializer()
    graphs = ReportGraphsSerializer()
