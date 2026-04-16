from __future__ import annotations

import logging

try:
    from celery import shared_task
except Exception:  # pragma: no cover
    shared_task = None  # type: ignore

logger = logging.getLogger(__name__)


if shared_task:

    @shared_task
    def recompute_therapist_dashboard_metrics(therapist_id: int) -> None:
        """
        Background task placeholder to recompute cached dashboard metrics.
        """

        from features.therapists.models import TherapistProfile
        from .services import TherapistDashboardService

        try:
            therapist = TherapistProfile.objects.get(id=therapist_id)
        except TherapistProfile.DoesNotExist:
            logger.warning("TherapistProfile %s not found in dashboard task", therapist_id)
            return

        # Call methods to warm cache; implementations can be extended as needed.
        TherapistDashboardService.visits_today(therapist=therapist)
        TherapistDashboardService.patient_stats(therapist=therapist)
        TherapistDashboardService.appointment_summary(therapist=therapist)
        TherapistDashboardService.revenue(therapist=therapist)

