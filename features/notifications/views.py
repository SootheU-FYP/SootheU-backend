from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from .services import NotificationService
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

