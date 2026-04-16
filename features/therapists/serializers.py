from rest_framework import serializers

from .models import (
    TherapistProfile,
    Speciality,
    Language,
    TherapistCertificate,
    TherapistAchievement,
    TherapistEducation,
)


class SpecialitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Speciality
        fields = ["id", "name"]


class LanguageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Language
        fields = ["id", "name"]


class TherapistCertificateSerializer(serializers.ModelSerializer):
    class Meta:
        model = TherapistCertificate
        fields = ["id", "title", "issuer", "issued_date", "expiry_date"]


class TherapistAchievementSerializer(serializers.ModelSerializer):
    class Meta:
        model = TherapistAchievement
        fields = ["id", "title", "description", "achieved_date"]


class TherapistEducationSerializer(serializers.ModelSerializer):
    class Meta:
        model = TherapistEducation
        fields = [
            "id",
            "institution",
            "degree",
            "field_of_study",
            "start_year",
            "end_year",
        ]


class TherapistProfileReadSerializer(serializers.ModelSerializer):
    specialities = SpecialitySerializer(many=True, read_only=True)
    languages = LanguageSerializer(many=True, read_only=True)
    certificates = TherapistCertificateSerializer(many=True, read_only=True)
    achievements = TherapistAchievementSerializer(many=True, read_only=True)
    educations = TherapistEducationSerializer(many=True, read_only=True)

    class Meta:
        model = TherapistProfile
        fields = [
            "id",
            "prof_details",
            "session_charge",
            "session_duration",
            "status",
            "pmcd_verified",
            "subscription_type",
            "subscription_start",
            "subscription_end",
            "average_rating",
            "specialities",
            "languages",
            "certificates",
            "achievements",
            "educations",
            "created_at",
            "updated_at",
        ]


class TherapistProfileUpdateSerializer(serializers.ModelSerializer):
    speciality_ids = serializers.ListField(
        child=serializers.IntegerField(), required=False, allow_empty=True
    )
    language_ids = serializers.ListField(
        child=serializers.IntegerField(), required=False, allow_empty=True
    )

    class Meta:
        model = TherapistProfile
        fields = [
            "prof_details",
            "session_charge",
            "session_duration",
            "status",
            "pmcd_verified",
            "subscription_type",
            "subscription_start",
            "subscription_end",
            "speciality_ids",
            "language_ids",
        ]

