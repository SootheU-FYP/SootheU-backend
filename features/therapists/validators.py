from rest_framework.permissions import BasePermission


class IsTherapistAccountHolder(BasePermission):
    """
    Therapist-only permission:
    - authenticated
    - role == "THERAPIST"
    - has therapist_profile
    """

    message = "Therapist account required."

    def has_permission(self, request, view):
        user = getattr(request, "user", None)
        if not user or not user.is_authenticated:
            return False
        if getattr(user, "role", None) != "THERAPIST":
            return False
        return hasattr(user, "therapist_profile")

