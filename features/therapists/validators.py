# from rest_framework.permissions import BasePermission


# class IsTherapistAccountHolder(BasePermission):
#     """
#     Therapist-only permission:
#     - authenticated
#     - role == "therapist" || "THERAPIST"
#     - has therapist_profile
#     """

#     message = "Therapist account required."

#     def has_permission(self, request, view):
#         user = getattr(request, "user", None)
#         # print("USER:", user)
#         # print("ROLE:", getattr(user, "role", None))
#         # print("AUTH:", user.is_authenticated)
#         if not user or not user.is_authenticated:
#             return False
#         # if getattr(user, "role", None) != ("therapist" or "THERAPIST"):
#         if user.role not in ["therapist", "THERAPIST"]:
#             return False
#         return hasattr(user, "therapist_profile")
    

# class IsClientAccountHolder(BasePermission):
#     """
#     Client-only permission:
#     - authenticated
#     - role == "client" || "CLIENT"
#     - does NOT have therapist_profile
#     """

#     message = "Client account required."

#     def has_permission(self, request, view):
#         user = getattr(request, "user", None)
#         if not user or not user.is_authenticated:
#             return False
#         if user.role not in ["client", "CLIENT"]:
#             return False
#         return not hasattr(user, "therapist_profile")  

from rest_framework.permissions import BasePermission


class IsTherapistAccountHolder(BasePermission):
    """
    Therapist-only permission:
    - authenticated
    - role == "THERAPIST" (uppercase)
    - has therapist_profile
    """

    message = "Therapist account required."

    def has_permission(self, request, view):
        user = getattr(request, "user", None)
        
        if not user or not user.is_authenticated:
            return False
        
        # Check for uppercase "THERAPIST" (not "therapist")
        if user.role != "THERAPIST":  # ← Use uppercase
            return False
            
        return hasattr(user, "therapist_profile")


class IsClientAccountHolder(BasePermission):
    """
    Client-only permission:
    - authenticated
    - role == "CLIENT" (uppercase)
    - does NOT have therapist_profile
    """

    message = "Client account required."

    def has_permission(self, request, view):
        user = getattr(request, "user", None)
        
        if not user or not user.is_authenticated:
            return False
            
        if user.role != "CLIENT":  # ← Use uppercase
            return False
            
        return not hasattr(user, "therapist_profile")