from rest_framework import serializers

from .models import Message


class MessageSerializer(serializers.ModelSerializer):
    sender_username = serializers.ReadOnlyField(source = 'sender.username')
    recipient_username = serializers.ReadOnlyField(source = "recipient.username")
    media_url = serializers.SerializerMethodField()

    class Meta:
        model = Message
        fields = [
            "id",
            'sender_username',
            "recipient_username",
            "content",
            "media_url",
            "timestamp",
            "is_read",
        ]

    def get_media_url(self, message_obj):
        request = self.context.get('request')
        if message_obj.media and request:
            return request.build_absolute_uri(message_obj.media.url)
        return None
