from rest_framework import serializers

from features.support_center.models import Feedback
from features.therapists.models import TherapistProfile


class TherapistApprovalSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source='user.email', read_only=True)
    user_name = serializers.CharField(source='user.name', read_only=True)

    class Meta:
        model = TherapistProfile
        fields = [
            'id',
            'user_email',
            'user_name',
            'pmcd_verified',
            'status',
            'session_charge',
            'session_duration',
            'created_at',
        ]
        read_only_fields = ['id', 'user_email', 'user_name', 'created_at']


class FeedbackManagementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feedback
        fields = ['id', 'name', 'email', 'subject', 'message', 'feedback_type', 'status', 'created_at']
        read_only_fields = ['id', 'name', 'email', 'subject', 'message', 'feedback_type', 'created_at']