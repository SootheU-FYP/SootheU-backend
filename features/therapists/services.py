from __future__ import annotations

from django.db import transaction, IntegrityError
from rest_framework.exceptions import NotFound, ValidationError

from .models import TherapistProfile, Speciality, Language


class TherapistService:
    @staticmethod
    def get_profile_for_user(*, user) -> TherapistProfile:
        try:
            return (
                TherapistProfile.objects.select_related("user")
                .prefetch_related(
                    "specialities",
                    "languages",
                    "certificates",
                    "achievements",
                    "educations",
                )
                .get(user=user)
            )
        except TherapistProfile.DoesNotExist:
            raise NotFound("Therapist profile not found.")

    @staticmethod
    def list_public_profiles():
        return (
            TherapistProfile.objects.select_related("user")
            .prefetch_related(
                "specialities",
                "languages",
                "certificates",
                "achievements",
                "educations",
            )
            .filter(status=TherapistProfile.Status.ACTIVE, pmcd_verified=True)
            .order_by("created_at")
        )

    @staticmethod
    def list_all_profiles():
        return (
            TherapistProfile.objects.select_related("user")
            .prefetch_related(
                "specialities",
                "languages",
                "certificates",
                "achievements",
                "educations",
            )
            .order_by("created_at")
        )

    @staticmethod
    @transaction.atomic
    def update_profile(*, therapist: TherapistProfile, data: dict) -> TherapistProfile:
        speciality_ids = data.pop("speciality_ids", None)
        language_ids = data.pop("language_ids", None)

        for attr, value in data.items():
            setattr(therapist, attr, value)
        therapist.save()

        # if speciality_ids is not None:
        #     specs = list(Speciality.objects.filter(id__in=speciality_ids))
        #     therapist.specialities.set(specs)

        # if language_ids is not None:
        #     langs = list(Language.objects.filter(id__in=language_ids))
        #     therapist.languages.set(langs)
        if speciality_ids is not None:
            specs = Speciality.objects.filter(id__in=speciality_ids)
            therapist.specialities.set(specs)

        if language_ids is not None:
            langs = Language.objects.filter(id__in=language_ids)
            therapist.languages.set(langs)

        # 🔥 FORCE REFRESH M2M CACHE
        therapist.refresh_from_db()

        return therapist

