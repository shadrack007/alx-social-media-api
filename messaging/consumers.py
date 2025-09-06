import json
from asgiref.sync import sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth import get_user_model
from django.core.exceptions import ObjectDoesNotExist
from pyasn1.debug import scope

from messaging.models import Message

User = get_user_model()


class PrivateChatConsumer(AsyncWebsocketConsumer):

    async def connect(self):

        # Reject unauthenticated users
        if self.scope['user'].is_anonymous:
            await self.close()
            return

        from uuid import UUID
        # IDs
        self.user_id = self.scope['user'].id

        try:
            self.other_user_id = UUID(self.scope['url_route']['kwargs']['user_id'])

            # check if recipient exists
            recipient = await sync_to_async(User.objects.get)(id = self.other_user_id)
        except (ValueError, ObjectDoesNotExist):
            
            await self.close()
            return
            # Unique room name
        users = sorted([str(self.user_id), str(self.other_user_id)])
        self.room_name = f"chat_{users[0]}_{users[1]}"

        # Join room group
        await self.channel_layer.group_add(
            self.room_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, code):
        if hasattr(self, "room_name") and self.room_name:
            await self.channel_layer.group_discard(
                self.room_name,
                self.channel_name
            )

    async def receive(self, text_data = None, bytes_data = None):
        data = json.loads(text_data)
        message = data["message"]

        # Save message to DB
        recipient = await sync_to_async(User.objects.get)(id = self.other_user_id)
        await sync_to_async(Message.objects.create)(
            sender = self.scope['user'],
            recipient = recipient,
            content = message
        )

        # Broadcast message to room
        await self.channel_layer.group_send(
            self.room_name,
            {
                "type": "chat_message",  # must match the consumer method below
                "message": message,
                "sender": self.user_id,
            }
        )

    # This method is called by Channels based on "type"
    async def chat_message(self, event):
        await self.send(
            text_data = json.dumps(
                {
                    "message": event["message"],
                    "sender": event["sender"],  # match key name
                }
            )
        )
