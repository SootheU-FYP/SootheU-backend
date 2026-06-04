# from django.urls import path, include

# from .views import (
#     #therapist views
#     ConversationSocketTokenView,
#     ConversationsView,
#     MarkConversationReadView,
#     MessageHistoryView,
#     SendMessageView,
#     UndoMessageView,
#     #client views
#     ClientConversationsView,
#     ClientMessageHistoryView,
#     ClientSendMessageView,
#     ClientUndoMessageView,
#     ClientMarkConversationReadView,
#     ClientSocketTokenView,
# )


# urlpatterns = [
#     # Therapist endpoints
#     path("", ConversationsView.as_view(), name="therapist-conversations"),
#     path(
#         "history/<int:conversation_id>/",
#         MessageHistoryView.as_view(),
#         name="therapist-message-history",
#     ),
#     path(
#         "read/<int:conversation_id>/",
#         MarkConversationReadView.as_view(),
#         name="therapist-mark-read",
#     ),
#     path(
#         "socket-token/<int:conversation_id>/",
#         ConversationSocketTokenView.as_view(),
#         name="therapist-conversation-socket-token",
#     ),
#     path("send/", SendMessageView.as_view(), name="therapist-send-message"),
#     path("undo/<int:message_id>/", UndoMessageView.as_view(), name="therapist-undo-message"),

#     # Client endpoints (can share some views)
#     path("client/", ClientConversationsView.as_view(), name="client-conversations"),
#     path("client/history/<int:conversation_id>/", MessageHistoryView.as_view(), name="client-message-history"),
#     path("client/send/", SendMessageView.as_view(), name="client-send-message"),
#     path("client/undo/<int:message_id>/", UndoMessageView.as_view(), name="client-undo-message"),
#     path("client/read/<int:conversation_id>/", MarkConversationReadView.as_view(), name="client-mark-read"),
#     path("client/socket-token/<int:conversation_id>/", ConversationSocketTokenView.as_view(), name="client-socket-token"),
# ]

from django.urls import path

from .views import (
    # Therapist views
    ConversationSocketTokenView,
    ConversationsView,
    MarkConversationReadView,
    MessageHistoryView,
    SendMessageView,
    UndoMessageView,
    # Client views
    ClientConversationsView,
    ClientMessageHistoryView,
    ClientSendMessageView,
    ClientUndoMessageView,
    ClientMarkConversationReadView,
    ClientSocketTokenView,
)

# Therapist URL patterns
therapist_urlpatterns = [
    path("", ConversationsView.as_view(), name="therapist-conversations"),
    path("history/<int:conversation_id>/", MessageHistoryView.as_view(), name="therapist-message-history"),
    path("read/<int:conversation_id>/", MarkConversationReadView.as_view(), name="therapist-mark-read"),
    path("socket-token/<int:conversation_id>/", ConversationSocketTokenView.as_view(), name="therapist-conversation-socket-token"),
    path("send/", SendMessageView.as_view(), name="therapist-send-message"),
    path("undo/<int:message_id>/", UndoMessageView.as_view(), name="therapist-undo-message"),
]

# Client URL patterns
client_urlpatterns = [
    path("", ClientConversationsView.as_view(), name="client-conversations"),
    path("history/<int:conversation_id>/", ClientMessageHistoryView.as_view(), name="client-message-history"),
    path("send/", ClientSendMessageView.as_view(), name="client-send-message"),
    path("undo/<int:message_id>/", ClientUndoMessageView.as_view(), name="client-undo-message"),
    path("read/<int:conversation_id>/", ClientMarkConversationReadView.as_view(), name="client-mark-read"),
    path("socket-token/<int:conversation_id>/", ClientSocketTokenView.as_view(), name="client-socket-token"),
]

# Default to therapist patterns
urlpatterns = therapist_urlpatterns