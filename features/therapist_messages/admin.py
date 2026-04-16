from django.contrib import admin

from .models import Conversation, Message


admin.site.register(Conversation)
admin.site.register(Message)
# @admin.register(Conversation)
# class ConversationAdmin(admin.ModelAdmin):
#     list_display = ("id", "therapist", "patient", "last_message_at", "created_at")
#     search_fields = (
#         "therapist__user__email",
#         "patient__email",
#         "patient__first_name",
#         "patient__last_name",
#     )
#     list_filter = ("last_message_at", "created_at")
#     date_hierarchy = "last_message_at"


# @admin.register(Message)
# class MessageAdmin(admin.ModelAdmin):
#     list_display = ("id", "conversation", "sender", "created_at")
#     search_fields = ("conversation__therapist__user__email", "sender__email")
#     list_filter = ("created_at",)
#     date_hierarchy = "created_at"

