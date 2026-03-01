from django.urls import path
from .views import (
    UserNotificationListView,
    MarkAllNotificationsAsReadView,

)

urlpatterns = [
    path("in-app/", UserNotificationListView.as_view(), name="user-notifications"),
    path("in-app/mark-all-read/", MarkAllNotificationsAsReadView.as_view(), name="mark-all-notifications-read",),

]