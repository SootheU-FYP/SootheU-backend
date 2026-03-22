from rest_framework import serializers
from .models import EmotionRecord


class EmotionRecordSerializer(serializers.ModelSerializer):
    client = serializers.PrimaryKeyRelatedField(read_only=True)
    mood_bucket = serializers.CharField(read_only=True)
    detected_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = EmotionRecord
        fields = [
            "id",
            "client",
            "emotion",
            "mood_bucket",
            "intensity",
            "source",
            "note",
            "detected_at",
        ]

    def validate_intensity(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("Intensity must be between 1 and 5.")
        return value

    def validate_emotion(self, value):
        valid_values = [choice[0] for choice in EmotionRecord.EmotionType.choices]
        if value not in valid_values:
            raise serializers.ValidationError("Invalid emotion.")
        return value

    def validate_source(self, value):
        valid_values = [choice[0] for choice in EmotionRecord.Source.choices]
        if value not in valid_values:
            raise serializers.ValidationError("Invalid source.")
        return value
