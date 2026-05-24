from ..models import Notification
from ..tasks import send_notification_email
from django.db import transaction
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError

class NotificationService:

    @staticmethod
    def notify_user(user, title, message, metadata=None, send_email=True, send_in_app=True):

        if not title or not message:
            raise ValidationError("Title and message are required")


        if send_in_app:
            Notification.objects.create(
                user=user,
                title=title,
                message=message,
                notification_type=Notification.NotificationType.IN_APP,
                status=Notification.NotificationStatus.SENT,
                metadata=metadata,
            )

        if send_email:
            with transaction.atomic():

                notification = Notification.objects.create(
                    user=user,
                    title=title,
                    message=message,
                    notification_type=Notification.NotificationType.EMAIL,
                    status=Notification.NotificationStatus.PENDING,
                    metadata=metadata,
                )

                transaction.on_commit(
                    lambda: send_notification_email.delay(notification.id)
                )


    @staticmethod
    def create_in_app_notification(user, title, message, metadata=None):
        if not title or not message:
            raise ValueError("Title and message are required")
        return Notification.objects.create(
            user=user,
            title=title,
            message=message,
            notification_type=Notification.NotificationType.IN_APP,
            status=Notification.NotificationStatus.SENT,
            metadata=metadata,
        )

    @staticmethod
    def create_email_notification(user, title, message, metadata=None):
        if not title or not message:
            raise ValueError("Title and message are required")
        
        # Use transaction to ensure notification is created before scheduling email task
        with transaction.atomic():
            notification = Notification.objects.create(
                user=user,
                title=title,
                message=message,
                notification_type=Notification.NotificationType.EMAIL,
                status=Notification.NotificationStatus.PENDING,
                metadata=metadata,
            )

            # Schedule email sending after transaction commits to ensure notification is saved to prevents orphan tasks if the transaction rolls back
            transaction.on_commit(
                lambda: send_notification_email.delay(notification.id) 
            )
        return notification

    @staticmethod
    def mark_all_as_read(user):
        Notification.objects.filter(
            user=user,
            notification_type=Notification.NotificationType.IN_APP,
            is_read=False
        ).update(is_read=True)

    @staticmethod
    def get_user_in_app_notifications(user):
        return Notification.objects.filter(
            user=user,
            notification_type=Notification.NotificationType.IN_APP
        )

    @staticmethod
    def delete_notification(user, notification_id):
        notification = Notification.objects.filter(
            id=notification_id,
            notification_type=Notification.NotificationType.IN_APP,
        ).first()
        
        if not notification:
            raise NotFound("Notification not found")

        if notification.user != user:
            raise PermissionDenied('You do not have permission to delete this notification.')
        
        notification.delete()

    @staticmethod
    def delete_all_user_notifications(user):
        Notification.objects.filter(
            user=user,
            notification_type=Notification.NotificationType.IN_APP
        ).delete()