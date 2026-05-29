import random
from datetime import timedelta

from django.db import transaction
from django.contrib.auth import authenticate
from django.utils import timezone
from rest_framework.exceptions import AuthenticationFailed, ValidationError
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User, EmailOTP, UserConsent
from features.clients.models import Client
from features.therapists.models import TherapistProfile
from features.notifications.services.email_services import EmailService
from features.mood_trackers.models import EmotionRecord
from features.coping_mechanisms.models import CopingMechanism
from features.appointments.models import Appointment
from features.intake_forms.models import OnboardingQuestionnaire


class UserService:

    @staticmethod
    def _create_email_otp(email):
        otp_code = f"{random.randint(0, 999999):06d}"
        expires_at = timezone.now() + timedelta(minutes=15)
        otp = EmailOTP.objects.create(
            email=email,
            code=otp_code,
            expires_at=expires_at,
        )
        return otp

    @staticmethod
    def send_registration_otp(email):
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("A user with this email already exists.")

        otp = UserService._create_email_otp(email)
        EmailService.send_email(
            to_email=email,
            subject="Your SootheU signup OTP",
            message=(
                f"Your SootheU verification code is {otp.code}. "
                "This code expires in 15 minutes."
            ),
        )
        return otp

    @staticmethod
    def verify_registration_otp(email, otp_code):
        try:
            otp = EmailOTP.objects.filter(email__iexact=email).latest("created_at")
        except EmailOTP.DoesNotExist:
            raise ValidationError("No OTP request found for this email.")

        if otp.is_verified:
            raise ValidationError("OTP has already been used.")

        if otp.is_expired():
            raise ValidationError("OTP has expired. Please request a new one.")

        if otp.attempts >= 5:
            raise ValidationError("Too many invalid OTP attempts.")

        if otp.code != otp_code:
            otp.attempts += 1
            otp.save(update_fields=["attempts"])
            raise ValidationError("Invalid OTP code.")

        otp.mark_verified()
        return True

    @staticmethod
    @transaction.atomic
    def register_user(validated_data):
        email = validated_data.get("email")
        if not email:
            raise ValidationError("Email is required to complete registration.")

        try:
            EmailOTP.objects.filter(email__iexact=email, is_verified=True).latest("created_at")
        except EmailOTP.DoesNotExist:
            raise ValidationError("Email OTP must be verified before registration.")

        user = User.objects.create_user(**validated_data)
        user.email_verified = True
        user.save(update_fields=["email_verified"])

        if user.role == User.Role.CLIENT:
            Client.objects.create(user=user)

        if user.role == User.Role.THERAPIST:
            TherapistProfile.objects.create(user=user)

        return user

    @staticmethod
    def login_user(email, password):
        user = authenticate(username=email, password=password)

        if not user:
            raise AuthenticationFailed("Invalid email or password.")

        if not user.email_verified:
            raise AuthenticationFailed("Email verification is required before login.")

        refresh = RefreshToken.for_user(user)
        return {
            "user": user,
            "access": str(refresh.access_token),
            "refresh": str(refresh)
        }

    @staticmethod
    def create_or_update_consent(user, validated_data):
        if not (
            validated_data.get("terms_accepted")
            and validated_data.get("privacy_accepted")
            and validated_data.get("health_disclaimer_accepted")
        ):
            raise ValidationError("All consent checkboxes must be accepted.")

        consent, _ = UserConsent.objects.update_or_create(
            user=user,
            defaults=validated_data,
        )
        return consent

    @staticmethod
    def determine_next_step(user):
        consent_exists = (
            hasattr(user, "consent")
            and user.consent.terms_accepted
            and user.consent.privacy_accepted
            and user.consent.health_disclaimer_accepted
        )
        if user.role == User.Role.CLIENT:
            questionnaire_exists = OnboardingQuestionnaire.objects.filter(user=user).exists()
            if not questionnaire_exists:
                return "questionnaire"
            if not consent_exists:
                return "consent"
            return "dashboard"

        if user.role == User.Role.THERAPIST:
            if not consent_exists:
                return "consent"
            return "therapist_dashboard"

        if user.role == User.Role.ADMIN:
            return "admin_portal"

        return "dashboard"

    @staticmethod
    def get_dashboard_data(user):
        latest_mood = None
        next_appointment = None
        coping_tools = []

        if hasattr(user, "client_profile"):
            latest_emotion = (
                EmotionRecord.objects.filter(client=user.client_profile)
                .order_by("-detected_at")
                .first()
            )
            if latest_emotion:
                latest_mood = {
                    "emotion": latest_emotion.emotion,
                    "mood_bucket": latest_emotion.mood_bucket,
                    "intensity": latest_emotion.intensity,
                    "note": latest_emotion.note,
                    "detected_at": latest_emotion.detected_at,
                }

            next_appointment_obj = (
                Appointment.objects.filter(client=user.client_profile, status=Appointment.AppointmentStatus.SCHEDULED)
                .order_by("scheduled_start")
                .first()
            )
            if next_appointment_obj:
                next_appointment = {
                    "id": next_appointment_obj.id,
                    "therapist_name": getattr(next_appointment_obj.therapist.user, "name", next_appointment_obj.therapist.user.email),
                    "scheduled_start": next_appointment_obj.scheduled_start,
                    "status": next_appointment_obj.status,
                }

        for tool in CopingMechanism.objects.all()[:4]:
            coping_tools.append({
                "id": tool.id,
                "label": tool.label,
                "category": tool.category,
                "duration_sec": tool.duration_sec,
                "text": tool.text,
            })

        consent = None
        if hasattr(user, "consent"):
            consent = {
                "terms_accepted": user.consent.terms_accepted,
                "privacy_accepted": user.consent.privacy_accepted,
                "health_disclaimer_accepted": user.consent.health_disclaimer_accepted,
                "accepted_at": user.consent.accepted_at,
            }

        return {
            "user": user,
            "consent": consent,
            "latest_mood": latest_mood,
            "next_appointment": next_appointment,
            "coping_tools": coping_tools,
            "daily_joke": "Why did the therapy journal cross the road? To get to the write side of things!",
        }

    @staticmethod
    def refresh_access_token(refresh_token):
        try:
            refresh = RefreshToken(refresh_token)
            access = refresh.access_token
            return {
                "access": str(access)
            }
        except Exception:
            raise AuthenticationFailed("Invalid or expired refresh token.")