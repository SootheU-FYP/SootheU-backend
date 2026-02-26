from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from django.utils.timezone import now
import logging

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    # If DRF didn't handle it, then it's 500 error
    if response is None:
        logger.exception("Unhandled exception", exc_info=exc)

        return Response(
            {
                "success": False,
                "error": {
                    "type": "server_error",
                    "message": "An unexpected error occurred.",
                    "timestamp": now().isoformat(),
                }
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    # Normalize message
    if isinstance(response.data, dict):
        message = response.data.get("detail", response.data)
    else:
        message = response.data

    return Response(
        {
            "success": False,
            "error": {
                "type": exc.__class__.__name__,
                "message": message,
                "timestamp": now().isoformat(),
            }
        },
        status=response.status_code
    )