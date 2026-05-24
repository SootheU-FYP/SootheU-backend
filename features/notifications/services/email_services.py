import logging
import sib_api_v3_sdk
from sib_api_v3_sdk.rest import ApiException
from django.conf import settings
from rest_framework.exceptions import ValidationError

logger = logging.getLogger(__name__)


class EmailService:

    @staticmethod
    def send_email(to_email, subject, message):

        api_key = getattr(settings, "BREVO_API_KEY", None)
        from_email = getattr(settings, "DEFAULT_FROM_EMAIL", None) or "noreply@localhost"

        if not api_key:
            if settings.DEBUG:
                logger.warning(
                    "BREVO_API_KEY is not configured. OTP email will be logged instead of sent."
                )
                logger.info("OTP email to %s: %s", to_email, message)
                return

            raise ValidationError(
                "Email service is not configured. Set BREVO_API_KEY and DEFAULT_FROM_EMAIL."
            )

        configuration = sib_api_v3_sdk.Configuration()
        configuration.api_key["api-key"] = api_key

        api_instance = sib_api_v3_sdk.TransactionalEmailsApi(
            sib_api_v3_sdk.ApiClient(configuration)
        )

        email = sib_api_v3_sdk.SendSmtpEmail(
            to=[{"email": to_email}],
            sender={"email": from_email},
            subject=subject,
            html_content=f"<p>{message}</p>",
        )

        try:
            api_instance.send_transac_email(email)

        except ApiException as e:
            if settings.DEBUG:
                logger.warning(
                    "Brevo API request failed; falling back to local logging. Error: %s", e
                )
                logger.info("OTP email to %s: %s", to_email, message)
                return

            raise ValidationError(
                "Failed to send OTP email. Check BREVO_API_KEY and email configuration."
            )