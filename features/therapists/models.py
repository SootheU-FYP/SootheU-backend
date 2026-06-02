# from django.db import models
# from django.conf import settings
# from django.core.exceptions import ValidationError


# class TherapistProfile(models.Model):
#     """
#     Primary therapist profile entity for the system.
#     """

#     class SubscriptionType(models.TextChoices):
#         BASIC = "basic", "Basic"
#         PRO = "pro", "Pro"

#     class Status(models.TextChoices):
#         ACTIVE = "active", "Active"
#         INACTIVE = "inactive", "Inactive"
#         SUSPENDED = "suspended", "Suspended"

#     user = models.OneToOneField(
#         settings.AUTH_USER_MODEL,
#         on_delete=models.CASCADE,
#         related_name="therapist_profile",
#     )

#     specialities = models.ManyToManyField(
#         "Speciality",
#         related_name="therapists",
#         blank=True,
#     )
#     languages = models.ManyToManyField(
#         "Language",
#         related_name="therapists",
#         blank=True,
#     )

#     prof_details = models.TextField(blank=True)
#     session_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
#     session_duration = models.PositiveIntegerField(help_text="Duration in minutes.", default=45)
#     status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
#     pmcd_verified = models.BooleanField(default=False)
#     subscription_type = models.CharField(
#         max_length=10,
#         choices=SubscriptionType.choices,
#         default=SubscriptionType.BASIC,
#     )
#     subscription_start = models.DateField(null=True, blank=True)
#     subscription_end = models.DateField(null=True, blank=True)
#     average_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)

#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     def clean(self):
#         # Ensure only users with THERAPIST role can have a Therapist profile.
#         from features.users.models import User

#         if self.user.role != User.Role.THERAPIST:
#             raise ValidationError(
#                 "Only users with therapist role can have a TherapistProfile."
#             )

#     def save(self, *args, **kwargs):
#         self.clean()
#         super().save(*args, **kwargs)

#     def __str__(self):
#         return f"Therapist Profile - {self.user.email}"


# class Speciality(models.Model):
#     name = models.CharField(max_length=100, unique=True)

#     def __str__(self):
#         return self.name


# class Language(models.Model):
#     name = models.CharField(max_length=100, unique=True)

#     def __str__(self):
#         return self.name


# class TherapistCertificate(models.Model):
#     therapist = models.ForeignKey(
#         TherapistProfile,
#         on_delete=models.CASCADE,
#         related_name="certificates",
#     )
#     title = models.CharField(max_length=255)
#     issuer = models.CharField(max_length=255)
#     issued_date = models.DateField()
#     expiry_date = models.DateField(null=True, blank=True)

#     def __str__(self):
#         return f"{self.title} - {self.therapist.user.email}"


# class TherapistAchievement(models.Model):
#     therapist = models.ForeignKey(
#         TherapistProfile,
#         on_delete=models.CASCADE,
#         related_name="achievements",
#     )
#     title = models.CharField(max_length=255)
#     description = models.TextField(blank=True)
#     achieved_date = models.DateField(null=True, blank=True)

#     def __str__(self):
#         return f"{self.title} - {self.therapist.user.email}"


# class TherapistEducation(models.Model):
#     therapist = models.ForeignKey(
#         TherapistProfile,
#         on_delete=models.CASCADE,
#         related_name="educations",
#     )
#     institution = models.CharField(max_length=255)
#     degree = models.CharField(max_length=255)
#     field_of_study = models.CharField(max_length=255)
#     start_year = models.PositiveIntegerField()
#     end_year = models.PositiveIntegerField(null=True, blank=True)

#     def __str__(self):
#         return f"{self.degree} - {self.therapist.user.email}"


from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError


def cnic_upload_path(instance, filename):
    return f"therapists/{instance.therapist.user.id}/cnic/{filename}"

def education_doc_upload_path(instance, filename):
    return f"therapists/{instance.therapist.user.id}/education/{filename}"

def certificate_doc_upload_path(instance, filename):
    return f"therapists/{instance.therapist.user.id}/certificates/{filename}"

def achievement_doc_upload_path(instance, filename):
    return f"therapists/{instance.therapist.user.id}/achievements/{filename}"


class TherapistProfile(models.Model):
    class SubscriptionType(models.TextChoices):
        BASIC = "basic", "Basic"
        PRO = "pro", "Pro"

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        INACTIVE = "inactive", "Inactive"
        SUSPENDED = "suspended", "Suspended"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="therapist_profile",
    )
    specialities = models.ManyToManyField("Speciality", related_name="therapists", blank=True)
    languages = models.ManyToManyField("Language", related_name="therapists", blank=True)

    prof_details = models.TextField(blank=True)
    session_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    session_duration = models.PositiveIntegerField(help_text="Duration in minutes.", default=45)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    pmcd_verified = models.BooleanField(default=False)
    subscription_type = models.CharField(
        max_length=10, choices=SubscriptionType.choices, default=SubscriptionType.BASIC,
    )
    subscription_start = models.DateField(null=True, blank=True)
    subscription_end = models.DateField(null=True, blank=True)
    average_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)

    # CNIC attachment — stored per-therapist
    cnic_document = models.FileField(
        upload_to=cnic_upload_path,
        null=True, blank=True,
        help_text="PDF or image of CNIC",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        from features.users.models import User
        if self.user.role != User.Role.THERAPIST:
            raise ValidationError("Only users with therapist role can have a TherapistProfile.")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Therapist Profile - {self.user.email}"


class Speciality(models.Model):
    name = models.CharField(max_length=100, unique=True)
    def __str__(self): return self.name


class Language(models.Model):
    name = models.CharField(max_length=100, unique=True)
    def __str__(self): return self.name


class TherapistCertificate(models.Model):
    therapist = models.ForeignKey(TherapistProfile, on_delete=models.CASCADE, related_name="certificates")
    title = models.CharField(max_length=255)
    issuer = models.CharField(max_length=255, blank=True)   # made optional
    issued_date = models.DateField(null=True, blank=True)   # made optional — was required before
    expiry_date = models.DateField(null=True, blank=True)
    document = models.FileField(
        upload_to=certificate_doc_upload_path,
        null=True, blank=True,
        help_text="Certificate file (PDF/image)",
    )
    def __str__(self): return f"{self.title} - {self.therapist.user.email}"


class TherapistAchievement(models.Model):
    therapist = models.ForeignKey(TherapistProfile, on_delete=models.CASCADE, related_name="achievements")
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    achieved_date = models.DateField(null=True, blank=True)
    document = models.FileField(
        upload_to=achievement_doc_upload_path,
        null=True, blank=True,
        help_text="Supporting document (PDF/image)",
    )
    def __str__(self): return f"{self.title} - {self.therapist.user.email}"


class TherapistEducation(models.Model):
    therapist = models.ForeignKey(TherapistProfile, on_delete=models.CASCADE, related_name="educations")
    institution = models.CharField(max_length=255)
    degree = models.CharField(max_length=255)
    field_of_study = models.CharField(max_length=255, blank=True)  # made optional
    start_year = models.PositiveIntegerField()
    end_year = models.PositiveIntegerField(null=True, blank=True)
    document = models.FileField(
        upload_to=education_doc_upload_path,
        null=True, blank=True,
        help_text="Degree certificate (PDF/image)",
    )
    def __str__(self): return f"{self.degree} - {self.therapist.user.email}"