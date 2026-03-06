from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Tuple

from django.db import transaction
from django.db.models import QuerySet
from django.utils import timezone
from rest_framework.exceptions import ValidationError, NotFound

from settings.constants import (
    BASIC_PERCENTAGE,
    PRO_PERCENTAGE,
    BASIC_FIXED_AMOUNT,
    PRO_FIXED_AMOUNT,
)
from features.appointments.models import Appointment
from features.slots.models import Slot
from features.therapists.models import TherapistProfile
from features.users.models import User


@dataclass(frozen=True)
class RevenueBreakdown:
    therapist_share: Decimal
    platform_share: Decimal


def calculate_revenue_for_session(
    therapist: TherapistProfile, session_fee: Decimal
) -> RevenueBreakdown:
    """
    Calculate revenue split for a single session based on therapist subscription.
    """

    if therapist.subscription_type == TherapistProfile.SubscriptionType.BASIC:
        percentage = BASIC_PERCENTAGE
        fixed = BASIC_FIXED_AMOUNT
    else:
        percentage = PRO_PERCENTAGE
        fixed = PRO_FIXED_AMOUNT

    platform_share = (session_fee * percentage) + fixed
    therapist_share = session_fee - platform_share
    return RevenueBreakdown(
        therapist_share=therapist_share, platform_share=platform_share
    )


class AppointmentService:
    """
    Appointment-related business logic lives here, not in views.
    """

    @staticmethod
    def list_for_therapist(therapist: TherapistProfile) -> QuerySet[Appointment]:
        return (
            Appointment.objects.filter(therapist=therapist)
            .select_related("client", "therapist")
            .order_by("-appointment_datetime")
        )

    @staticmethod
    @transaction.atomic
    def create_from_slot(
        *, client: User, therapist: TherapistProfile, slot_id: int, fee: Decimal
    ) -> Appointment:
        if client.role not in (User.Role.PATIENT, User.Role.CLIENT):
            raise ValidationError("Only patients can book appointments.")

        try:
            slot = (
                Slot.objects.select_for_update()
                .select_related("therapist")
                .get(id=slot_id, therapist=therapist)
            )
        except Slot.DoesNotExist:
            raise NotFound("Slot not found for this therapist.")

        if slot.is_booked:
            raise ValidationError("Slot is already booked.")

        if slot.start_time < timezone.now():
            raise ValidationError("Cannot book a slot in the past.")

        duration_minutes = slot.duration

        appointment = Appointment.objects.create(
            client=client,
            therapist=therapist,
            slot=slot,
            appointment_datetime=slot.start_time,
            duration_minutes=duration_minutes,
            status=Appointment.AppointmentStatus.SCHEDULED,
            fee=fee,
        )

        slot.is_booked = True
        slot.save(update_fields=["is_booked"])

        return appointment

