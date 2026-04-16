from __future__ import annotations

import logging

try:
    from celery import shared_task
except Exception:  # pragma: no cover
    shared_task = None  # type: ignore

logger = logging.getLogger(__name__)


if shared_task:

    @shared_task
    def recompute_therapist_reports(therapist_id: int) -> None:
        """
        Background task placeholder to recompute therapist reports and warm cache.
        """

        from features.therapists.models import TherapistProfile
        from .services import TherapistReportsService

        try:
            therapist = TherapistProfile.objects.get(id=therapist_id)
        except TherapistProfile.DoesNotExist:
            logger.warning("TherapistProfile %s not found in reports task", therapist_id)
            return

        # Warm up several report groupings.
        for group_by in ("day", "week", "month", "year"):
            TherapistReportsService.report(therapist=therapist, group_by=group_by)

