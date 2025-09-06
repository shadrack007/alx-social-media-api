import json

from asgiref.sync import sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth import get_user_model

from messaging.models import Message

User = get_user_model()


class PrivateChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # extract user id from the url
        self.user_Id = self.scope['user'].id
        self.other_user_id = self.scope['url_route']['kwargs']['user_id']

        # create a unique room name
        users = sorted([str(self.user_id), str(self.other_user_id)])
        self.room_name = f"chat_{users[0]}_{users[1]}"

        # Join the room group
        await self.channel_layer.group_add(
            self.room_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, code):
        await self.channel_layer.group_discard(
            self.room_name,
            self.channel_name
        )

    async def receive(self, text_data = None, bytes_data = None):
        data = json.loads(text_data)
        message = data["message"]

        # Save the message after receiving it
        recipient = await sync_to_async(User.objects.get)(id = self.other_user_id)
        await sync_to_async(Message.objects.create)(
            sender = self.scope['user'],
            recipient = recipient,
            content = message
        )

        # broadcast message to both users in a room
        await self.channel_layer.group_send(
            self.room_name, {
                "type": "Chat_message",
                "message": message,
                "sender": self.user_Id,
            }
        )

    async def chat_meesage(self, event):
        await self.send(
            text_data = json.dumps(
                {
                    "message": event["message"],
                    "sender": event["Sender"],
                }
            )
        )
