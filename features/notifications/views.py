from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from .services.notification_services import NotificationService
from .serializers import NotificationSerializer



class UserNotificationListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        notifications = NotificationService.get_user_in_app_notifications(request.user)
        serializer = NotificationSerializer(notifications, many=True)
        return Response(serializer.data)


class MarkAllNotificationsAsReadView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request):
        NotificationService.mark_all_as_read(request.user)
        return Response(
            {"message": "All notifications marked as read"},
            status=status.HTTP_200_OK
        )


class DeleteNotificationView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, notification_id):
        NotificationService.delete_notification(request.user, notification_id)
        return Response({"message": "Notification deleted"}, status=status.HTTP_204_NO_CONTENT)


class DeleteAllNotificationsView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request):
        NotificationService.delete_all_user_notifications(request.user)
        return Response(
            {"message": "All notifications deleted"},
            status=status.HTTP_204_NO_CONTENT
        )