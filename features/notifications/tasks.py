from celery import shared_task
from django.utils import timezone
from django.core.mail import send_mail
from .models import Notification


@shared_task(bind=True, max_retries=3)
def send_notification_email(self, notification_id):
    try:
        notification = Notification.objects.get(id=notification_id)

        send_mail(
            subject=notification.title,
            message=notification.message,
            from_email=None,
            recipient_list=[notification.user.email],
            fail_silently=False,
        )

        notification.status = Notification.NotificationStatus.SENT
        notification.sent_at = timezone.now()
        notification.save(update_fields=["status", "sent_at"])

    except Exception as exc:
        notification.status = Notification.NotificationStatus.FAILED
        notification.save(update_fields=["status"])

        raise self.retry(exc=exc, countdown=60)