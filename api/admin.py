from django.contrib import admin
from api.models import *

# Register your models here.
class ChatAdmin(admin.ModelAdmin):
    list_display = ('group', 'content', 'timestamp')
    list_filter = ('group', 'timestamp')
    search_fields = ('content',)
admin.site.register(Chat, ChatAdmin)

class GroupAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
admin.site.register(Group, GroupAdmin)