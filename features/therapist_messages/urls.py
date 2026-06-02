from django.urls import path, include

from .views import (
    ConversationSocketTokenView,
    ConversationsView,
    MarkConversationReadView,
    MessageHistoryView,
    SendMessageView,
    UndoMessageView,
)


urlpatterns = [
    path("", ConversationsView.as_view(), name="therapist-conversations"),
    path(
        "history/<int:conversation_id>/",
        MessageHistoryView.as_view(),
        name="therapist-message-history",
    ),
    path(
        "read/<int:conversation_id>/",
        MarkConversationReadView.as_view(),
        name="therapist-mark-read",
    ),
    path(
        "socket-token/<int:conversation_id>/",
        ConversationSocketTokenView.as_view(),
        name="therapist-conversation-socket-token",
    ),
    path("send/", SendMessageView.as_view(), name="therapist-send-message"),
    path("undo/<int:message_id>/", UndoMessageView.as_view(), name="therapist-undo-message"),
]

