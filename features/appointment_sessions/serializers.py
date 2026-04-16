from rest_framework import serializers


class JoinSessionResponseSerializer(serializers.Serializer):
    message = serializers.CharField()
    meeting_link = serializers.URLField()
    status = serializers.CharField()


class EndSessionResponseSerializer(serializers.Serializer):
    message = serializers.CharField()
    status = serializers.CharField()