from rest_framework import serializers
from .models import EmotionRecord


class EmotionRecordSerializer(serializers.ModelSerializer):
    client = serializers.PrimaryKeyRelatedField(read_only=True)
    mood_bucket = serializers.CharField(read_only=True)
    detected_at = serializers.DateTimeField(required=False, allow_null=True)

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


class MoodCountItemSerializer(serializers.Serializer):
    key = serializers.CharField()
    label = serializers.CharField()
    count = serializers.IntegerField()


class MoodCountResponseSerializer(serializers.Serializer):
    period = serializers.CharField()
    group_by = serializers.CharField()
    total = serializers.IntegerField()
    items = MoodCountItemSerializer(many=True)


class MoodChartPointSerializer(serializers.Serializer):
    label = serializers.CharField()
    score = serializers.FloatField()
    count = serializers.IntegerField()


class MoodChartResponseSerializer(serializers.Serializer):
    period = serializers.CharField()
    points = MoodChartPointSerializer(many=True)


class EmotionNoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmotionRecord
        fields = [
            "id",
            "emotion",
            "mood_bucket",
            "intensity",
            "note",
            "source",
            "detected_at",
        ]


class EmotionNoteListResponseSerializer(serializers.Serializer):
    emotion = serializers.CharField()
    total_notes = serializers.IntegerField()
    results = EmotionNoteSerializer(many=True)