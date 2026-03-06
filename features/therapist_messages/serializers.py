from rest_framework import serializers


class ConversationSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    patient_id = serializers.IntegerField()
    patient_name = serializers.CharField()
    last_message_at = serializers.DateTimeField()


class MessageSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    sender_id = serializers.IntegerField()
    text = serializers.CharField(allow_blank=True)
    attachment_url = serializers.URLField(allow_blank=True)
    created_at = serializers.DateTimeField()


class SendMessageSerializer(serializers.Serializer):
    patient_id = serializers.IntegerField()
    text = serializers.CharField(required=False, allow_blank=True)
    attachment_url = serializers.URLField(required=False, allow_blank=True)

