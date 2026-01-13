from channels.consumer import SyncConsumer, AsyncConsumer
from channels.exceptions import StopConsumer
from time import sleep
import asyncio
from asgiref.sync import async_to_sync
import json
from api.models import Chat, Group
from channels.db import database_sync_to_async

class MySyncConsumer(SyncConsumer):
    def websocket_connect(self, event):
        self.group_name = self.scope['url_route']['kwargs']['group']
        async_to_sync(self.channel_layer.group_add)(
            self.group_name,
            self.channel_name
        )
        self.send({
            "type": "websocket.accept"
        })

    def websocket_receive(self, event):
        data = json.loads(event['text'])
        data['user'] = self.scope['user'].username
        if self.scope['user'].is_authenticated:
            Chat.objects.create(
                group=Group.objects.get(name=self.group_name),
                content=data['message']
            )
            async_to_sync(self.channel_layer.group_send)(
                self.group_name,
                {
                    "type": "chat.message",
                    "message": data
                }
            )
        else:
            self.send({
                "type": "websocket.send",
                "text": json.dumps({"message": "Authentication required", "user":"Unknown"})
            })
        
    def chat_message(self, event):
        self.send({
            "type": "websocket.send",
            "text": json.dumps({"message": event['message']['message'], "user": event['message']['user']})
        })

    def websocket_disconnect(self, event):
        print("WebSocket disconnected",event)
        async_to_sync(self.channel_layer.group_discard)(
            self.group_name,
            self.channel_name
        )
        raise StopConsumer()


class MyAsyncConsumer(AsyncConsumer):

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
        await self.send({
            "type": "websocket.accept"
        })

    async def websocket_receive(self, event):
        text = event.get('text', '')
        data = json.loads(text)
        message = data['message']
        if self.scope['user'].is_authenticated:
            await self.save_message(message)
            await self.channel_layer.group_send(
                self.group_name,
                {
                    "type": "chat.message",
                    "message": message
                }
            )
        else:
            await self.send({
                "type": "websocket.send",
                "text": json.dumps({"message": "Authentication required"})
            })
    async def chat_message(self, event):
        message = event['message']
        await self.send({
            "type": "websocket.send",
            "text": json.dumps({"message": message})
        })

    async def websocket_disconnect(self, event):
        print("WebSocket disconnected",event)
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )
        raise StopConsumer()