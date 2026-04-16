from django.urls import path
from .views import (
    UserNotificationListView,
    MarkAllNotificationsAsReadView,
    DeleteNotificationView,
    DeleteAllNotificationsView,
)

urlpatterns = [
    path("in-app/", UserNotificationListView.as_view(), name="user-notifications"),
    path("in-app/mark-all-read/", MarkAllNotificationsAsReadView.as_view(), name="mark-all-notifications-read",),
    path("in-app/<int:notification_id>/delete/", DeleteNotificationView.as_view(), name="delete-notification"),
    path("in-app/delete-all/", DeleteAllNotificationsView.as_view(), name="delete-all-notifications"),
]