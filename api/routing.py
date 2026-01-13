from django.urls import path
from api.consumers import MyAsyncConsumer, MySyncConsumer
from api.consumer import MyWebSocketConsumer
from api.jsonconsumers import MyJsonWebSocketConsumer, MyAsyncJsonWebSocketConsumer

websocket_urlpatterns = [
    path('ws/sc/<str:group>/', MySyncConsumer.as_asgi()),
    path('ws/ac/<str:group>/', MyAsyncConsumer.as_asgi()),
    path('ws/wc/<str:group>/', MyWebSocketConsumer.as_asgi()),
    path('ws/jc/<str:group>/', MyJsonWebSocketConsumer.as_asgi()),
    path('ws/ajc/<str:group>/', MyAsyncJsonWebSocketConsumer.as_asgi()),
]