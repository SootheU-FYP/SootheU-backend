from django.contrib import admin

from .models import (
    TherapistProfile,
    Speciality,
    Language,
    TherapistCertificate,
    TherapistAchievement,
    TherapistEducation,
)


@admin.register(TherapistProfile)
class TherapistProfileAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "status",
        "subscription_type",
        "session_charge",
        "average_rating",
        "pmcd_verified",
        "created_at",
    )
    list_filter = ("status", "subscription_type", "pmcd_verified", "created_at")
    search_fields = ("user__email", "user__first_name", "user__last_name")
    readonly_fields = ("created_at", "updated_at")
    date_hierarchy = "created_at"


@admin.register(Speciality)
class SpecialityAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Language)
class LanguageAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(TherapistCertificate)
class TherapistCertificateAdmin(admin.ModelAdmin):
    list_display = ("title", "therapist", "issuer", "issued_date", "expiry_date")
    search_fields = ("title", "issuer", "therapist__user__email")
    list_filter = ("issued_date", "expiry_date")
    date_hierarchy = "issued_date"


@admin.register(TherapistAchievement)
class TherapistAchievementAdmin(admin.ModelAdmin):
    list_display = ("title", "therapist", "achieved_date")
    search_fields = ("title", "therapist__user__email")
    list_filter = ("achieved_date",)
    date_hierarchy = "achieved_date"


@admin.register(TherapistEducation)
class TherapistEducationAdmin(admin.ModelAdmin):
    list_display = (
        "therapist",
        "institution",
        "degree",
        "field_of_study",
        "start_year",
        "end_year",
    )
    search_fields = ("institution", "degree", "therapist__user__email")