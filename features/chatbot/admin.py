from django.contrib import admin
from .models.chat_message import ChatMessage
from .models.chat_session import ChatSession
from .models.message_emotion_analysis import MessageEmotionAnalysis

# Register your models here.
admin.site.register(ChatMessage)
admin.site.register(ChatSession)
admin.site.register(MessageEmotionAnalysis)