from rest_framework import serializers
from .models import Review


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ['id', 'reviewer_name', 'reviewer_type', 'rating', 'title', 'content', 'created_at']
        read_only_fields = ['id', 'created_at']


class ReviewStatisticsSerializer(serializers.Serializer):
    """Serializer for review statistics"""
    average_rating = serializers.FloatField()
    total_reviews = serializers.IntegerField()
    rating_breakdown = serializers.ListField(
        child=serializers.DictField()
    )
