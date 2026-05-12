from django.db import transaction

from features.support_center.models import Feedback
from features.therapists.models import TherapistProfile


class AdminPortalService:

    def get_pending_therapists(self):
        return TherapistProfile.objects.filter(pmcd_verified=False)

    def review_therapist(self, therapist_profile_id, action, reason=None):
        with transaction.atomic():
            therapist_profile = TherapistProfile.objects.select_for_update().get(id=therapist_profile_id)

            if action == 'approve':
                therapist_profile.pmcd_verified = True
                therapist_profile.status = TherapistProfile.Status.ACTIVE
            elif action == 'reject':
                therapist_profile.pmcd_verified = False
                therapist_profile.status = TherapistProfile.Status.INACTIVE
            else:
                raise ValueError("Action must be 'approve' or 'reject'.")

            therapist_profile.save(update_fields=['pmcd_verified', 'status', 'updated_at'])
            return therapist_profile

    def update_feedback_status(self, feedback_id, status):
        feedback = Feedback.objects.get(id=feedback_id)
        feedback.status = status
        feedback.save(update_fields=['status', 'updated_at'])
        return feedback