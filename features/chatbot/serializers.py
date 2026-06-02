from rest_framework import serializers


class AnalyzeMessageSerializer(serializers.Serializer):

    session_id = serializers.UUIDField(
        required=False
    )

    message = serializers.CharField()


class GenerateResponseSerializer(serializers.Serializer):

    session_id = serializers.UUIDField()

    message = serializers.CharField()