from rest_framework import serializers


class ConversationSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    client_id = serializers.IntegerField()
    client_name = serializers.CharField()
    last_message_at = serializers.DateTimeField()
    unread_count = serializers.IntegerField()


class MessageSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    conversation_id = serializers.IntegerField()
    sender_id = serializers.IntegerField()
    text = serializers.CharField(allow_blank=True)
    attachment_url = serializers.URLField(allow_blank=True)
    is_read = serializers.BooleanField()
    read_at = serializers.DateTimeField(allow_null=True)
    created_at = serializers.DateTimeField()


class SendMessageSerializer(serializers.Serializer):
    client_id = serializers.IntegerField(required=False)
    conversation_id = serializers.IntegerField(required=False)
    text = serializers.CharField(required=False, allow_blank=True)
    attachment_url = serializers.URLField(required=False, allow_blank=True)

    def validate(self, attrs):
        if not attrs.get("client_id") and not attrs.get("conversation_id"):
            raise serializers.ValidationError(
                "Either client_id or conversation_id is required."
            )
        if not attrs.get("text") and not attrs.get("attachment_url"):
            raise serializers.ValidationError("Message text or attachment_url is required.")
        return attrs


class MessageHistorySerializer(serializers.Serializer):
    conversation_id = serializers.IntegerField()
    client_id = serializers.IntegerField()
    messages = MessageSerializer(many=True)

