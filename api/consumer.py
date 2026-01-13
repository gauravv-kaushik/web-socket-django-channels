from channels.generic.websocket import WebsocketConsumer , AsyncWebsocketConsumer
import json
from api.models import Chat, Group
from asgiref.sync import async_to_sync

class MyWebSocketConsumer(WebsocketConsumer):
    def connect(self):
        self.group_name = self.scope['url_route']['kwargs']['group']
        async_to_sync(self.channel_layer.group_add)(
            self.group_name,
            self.channel_name
        )
        self.accept()
        # self.close()

    def receive(self, text_data=None, bytes_data=None):
        data = json.loads(text_data)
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
            self.send(text_data=json.dumps({"message": "Authentication required", "user":"Unknown"}))
        
    def chat_message(self, event):
        self.send(text_data=json.dumps({"message": event['message']['message'], "user": event['message']['user']}))

    def disconnect(self, close_code):
        print("WebSocket disconnected",close_code)
        async_to_sync(self.channel_layer.group_discard)(
            self.group_name,
            self.channel_name
        )