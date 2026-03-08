from celery import shared_task
from django.utils import timezone
from .models import Notification
from features.notifications.services.email_services import EmailService

@shared_task(bind=True, max_retries=3)
def send_notification_email(self, notification_id):

    notification = None
    try:
        notification = Notification.objects.get(id=notification_id)
        
        EmailService.send_email(
            to_email=notification.user.email,
            subject=notification.title,
            message=notification.message,
        )
        notification.status = Notification.NotificationStatus.SENT
        notification.sent_at = timezone.now()
        notification.save(update_fields=["status", "sent_at"])

    except Notification.DoesNotExist:
        return
    
    except Exception as exc:
        if notification:
            notification.status = Notification.NotificationStatus.FAILED
            notification.save(update_fields=["status"])

        raise self.retry(exc=exc, countdown=60)