from rest_framework import serializers

from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    sender_username = serializers.ReadOnlyField(source = 'sender.username')
    recipient_username = serializers.ReadOnlyField(source = 'recipient.username')

    class Meta:
        model = Notification
        fields = ['id', 'sender_username', 'recipient_username', 'notificaiton_type'
                                                                 'post', 'is_read', 'created_at',
                  ]
