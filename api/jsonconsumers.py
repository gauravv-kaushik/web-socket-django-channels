from channels.generic.websocket import JsonWebsocketConsumer, AsyncJsonWebsocketConsumer
import json
from api.models import Chat, Group
from asgiref.sync import async_to_sync
from channels.exceptions import StopConsumer
from channels.db import database_sync_to_async


class MyJsonWebSocketConsumer(JsonWebsocketConsumer):
    def connect(self):
        self.group_name = self.scope['url_route']['kwargs']['group']
        async_to_sync(self.channel_layer.group_add)(
            self.group_name,
            self.channel_name
        )
        self.accept()
    
    def receive_json(self, content, **kwargs):
        content['user'] = self.scope['user'].username
        if self.scope['user'].is_authenticated:
            Chat.objects.create(
                group=Group.objects.get(name=self.group_name),
                content=content['message']
            )
            async_to_sync(self.channel_layer.group_send)(
                self.group_name,
                {
                    "type": "chat.message",
                    "message": content
                }
            )
        else:
            self.send_json({"message": "Authentication required", "user":"Unknown"})
    
    def chat_message(self, event):
        self.send_json({"message": event['message']['message'], "user": event['message']['user']})
    
    def disconnect(self, close_code):
        print("WebSocket disconnected",close_code)
        async_to_sync(self.channel_layer.group_discard)(
            self.group_name,
            self.channel_name
        )

class MyAsyncJsonWebSocketConsumer(AsyncJsonWebsocketConsumer):
    
    @database_sync_to_async
    def save_message(self, message):
        group = Group.objects.get(name=self.group_name)
        Chat.objects.create(group=group, content=message)

    async def websocket_connect(self, event):
        self.group_name = self.scope['url_route']['kwargs']['group']
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )
        await self.accept()

    async def websocket_receive(self, event):
        data = json.loads(event['text'])
        data['user'] = self.scope['user'].username
        if self.scope['user'].is_authenticated:
            await self.save_message(data['message'])
            await self.channel_layer.group_send(
                self.group_name,
                {
                    "type": "chat.message",
                    "message": data
                }
            )
        else:
            await self.send_json({"message": "Authentication required", "user":"Unknown"})

    async def chat_message(self, event):
        await self.send_json({"message": event['message']['message'], "user": event['message']['user']})

    async def websocket_disconnect(self, event):
        print("WebSocket disconnected",event)
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )
        raise StopConsumer()
    