from django.http import JsonResponse
from django.shortcuts import render
from api.models import *
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

def index(request, group):
    group_obj, created = Group.objects.get_or_create(name=group)
    chats = Chat.objects.filter(group=group_obj).order_by('timestamp')
    chats = list(chats.values())
    return render(request, 'app/index.html', {'group': group_obj.name, 'chats': chats})

def messageFromOutside(request):
    channel_layer = get_channel_layer()
    group_name = request.GET.get('group', 'default')
    message = request.GET.get('message', 'Hello from outside!')
    async_to_sync(channel_layer.group_send)(
        group_name,
        {
            "type": "chat.message",
            "message": {"message": message, "user": "External"}
        }
    )
    return JsonResponse({"status": "message sent"})