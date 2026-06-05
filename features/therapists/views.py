# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework.permissions import AllowAny, IsAuthenticated

# from .validators import IsTherapistAccountHolder, IsClientAccountHolder
# from .serializers import TherapistProfileReadSerializer, TherapistProfileUpdateSerializer
# from .services import TherapistService
# from rest_framework import status
# from .models import (
#     TherapistCertificate,
#     TherapistAchievement,
#     TherapistEducation,
# )
# from .serializers import (
#     TherapistCertificateSerializer,
#     TherapistAchievementSerializer,
#     TherapistEducationSerializer,
# )
# from .models import Speciality
# from .serializers import SpecialitySerializer
# from rest_framework.permissions import IsAuthenticated


# try:
#     from drf_spectacular.utils import extend_schema
# except Exception:  # pragma: no cover
#     def extend_schema(*args, **kwargs):  # type: ignore
#         def decorator(func):
#             return func

#         return decorator


# class TherapistProfileListView(APIView):
#     permission_classes = [IsAuthenticated]

#     def get(self, request):
#         profiles = TherapistService.list_public_profiles()
#         serializer = TherapistProfileReadSerializer(profiles, many=True)
#         return Response(serializer.data)


# class TherapistProfileAllListView(APIView):
#     permission_classes = [IsAuthenticated, IsClientAccountHolder]

#     def get(self, request):
#         profiles = TherapistService.list_all_profiles()
#         serializer = TherapistProfileReadSerializer(profiles, many=True)
#         return Response(serializer.data)


# class MyTherapistProfileView(APIView):
#     permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

#     @extend_schema(responses=TherapistProfileReadSerializer)
#     def get(self, request):
#         profile = TherapistService.get_profile_for_user(user=request.user)
#         return Response(TherapistProfileReadSerializer(profile).data)

#     @extend_schema(request=TherapistProfileUpdateSerializer, responses=TherapistProfileReadSerializer)
#     def patch(self, request):
#         profile = TherapistService.get_profile_for_user(user=request.user)
#         serializer = TherapistProfileUpdateSerializer(profile, data=request.data, partial=True)
#         serializer.is_valid(raise_exception=True)
#         updated = TherapistService.update_profile(therapist=profile, data=dict(serializer.validated_data))
#         return Response(TherapistProfileReadSerializer(updated).data)

# # Certificate View

# class TherapistCertificateView(APIView):
#     permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

#     def get(self, request):
#         profile = request.user.therapist_profile
#         data = profile.certificates.all()
#         return Response(TherapistCertificateSerializer(data, many=True).data)

#     def post(self, request):
#         profile = request.user.therapist_profile
#         serializer = TherapistCertificateSerializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         serializer.save(therapist=profile)
#         return Response(serializer.data, status=status.HTTP_201_CREATED)

#     def delete(self, request):
#         cert_id = request.data.get("id")
#         profile = request.user.therapist_profile

#         try:
#             obj = TherapistCertificate.objects.get(id=cert_id, therapist=profile)
#             obj.delete()
#             return Response({"message": "Deleted"})
#         except TherapistCertificate.DoesNotExist:
#             return Response({"error": "Not found"}, status=404)


# # Achievements View
# class TherapistAchievementView(APIView):
#     permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

#     def get(self, request):
#         profile = request.user.therapist_profile
#         data = profile.achievements.all()
#         return Response(TherapistAchievementSerializer(data, many=True).data)

#     def post(self, request):
#         profile = request.user.therapist_profile
#         serializer = TherapistAchievementSerializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         serializer.save(therapist=profile)
#         return Response(serializer.data, status=status.HTTP_201_CREATED)

#     def delete(self, request):
#         obj_id = request.data.get("id")
#         profile = request.user.therapist_profile

#         try:
#             obj = TherapistAchievement.objects.get(id=obj_id, therapist=profile)
#             obj.delete()
#             return Response({"message": "Deleted"})
#         except TherapistAchievement.DoesNotExist:
#             return Response({"error": "Not found"}, status=404)
        
# #Education View
# class TherapistEducationView(APIView):
#     permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

#     def get(self, request):
#         profile = request.user.therapist_profile
#         data = profile.educations.all()
#         return Response(TherapistEducationSerializer(data, many=True).data)

#     def post(self, request):
#         profile = request.user.therapist_profile
#         serializer = TherapistEducationSerializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         serializer.save(therapist=profile)
#         return Response(serializer.data, status=status.HTTP_201_CREATED)

#     def delete(self, request):
#         obj_id = request.data.get("id")
#         profile = request.user.therapist_profile

#         try:
#             obj = TherapistEducation.objects.get(id=obj_id, therapist=profile)
#             obj.delete()
#             return Response({"message": "Deleted"})
#         except TherapistEducation.DoesNotExist:
#             return Response({"error": "Not found"}, status=404)


# #Specialities
# class TherapistSpecialityView(APIView):
#     permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

#     def get(self, request):
#         profile = request.user.therapist_profile
#         data = profile.specialities.all()
#         return Response(SpecialitySerializer(data, many=True).data)

#     # def post(self, request):
#     #     profile = request.user.therapist_profile

#     #     speciality_ids = request.data.get("speciality_ids", [])

#     #     profile.specialities.set(
#     #         Speciality.objects.filter(id__in=speciality_ids)
#     #     )

#     #     return Response({"message": "Specialities updated"})
#     def post(self, request):
#         profile = request.user.therapist_profile

#         name = request.data.get("name")

#         if not name:
#             return Response({"error": "name required"}, status=400)

#         speciality, _ = Speciality.objects.get_or_create(name=name)

#         profile.specialities.add(speciality)

#         return Response({
#             "added": speciality.id,
#             "name": speciality.name
#         })

#     def delete(self, request):
#         profile = request.user.therapist_profile
#         profile.specialities.clear()
#         return Response({"message": "All specialities removed"})
    

# #Language View
# from .models import Language
# from .serializers import LanguageSerializer


# class TherapistLanguageView(APIView):
#     permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

#     def get(self, request):
#         profile = request.user.therapist_profile
#         data = profile.languages.all()
#         return Response(LanguageSerializer(data, many=True).data)

#     # def post(self, request):
#     #     profile = request.user.therapist_profile

#     #     language_ids = request.data.get("language_ids", [])

#     #     profile.languages.set(
#     #         Language.objects.filter(id__in=language_ids)
#     #     )

#     #     return Response({"message": "Languages updated"})
#     def post(self, request):
#         profile = request.user.therapist_profile

#         name = request.data.get("name")

#         if not name:
#             return Response({"error": "name required"}, status=400)

#         language, _ = Language.objects.get_or_create(name=name)

#         profile.languages.add(language)

#         return Response({
#             "added": language.id,
#             "name": language.name
#         })

#     def delete(self, request):
#         profile = request.user.therapist_profile
#         profile.languages.clear()
#         return Response({"message": "All languages removed"})

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework import status

from .validators import IsTherapistAccountHolder, IsClientAccountHolder
from .serializers import (
    TherapistProfileReadSerializer,
    TherapistProfileUpdateSerializer,
    TherapistCertificateSerializer,
    TherapistAchievementSerializer,
    TherapistEducationSerializer,
    SpecialitySerializer,
    LanguageSerializer,
)
from .services import TherapistService
from .models import (
    TherapistCertificate,
    TherapistAchievement,
    TherapistEducation,
    Speciality,
    Language,
)

try:
    from drf_spectacular.utils import extend_schema
except Exception:
    def extend_schema(*args, **kwargs):
        def decorator(func): return func
        return decorator


class TherapistProfileListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profiles = TherapistService.list_public_profiles()
        serializer = TherapistProfileReadSerializer(profiles, many=True)
        return Response(serializer.data)


class TherapistProfileAllListView(APIView):
    permission_classes = [IsAuthenticated, IsClientAccountHolder]

    def get(self, request):
        profiles = TherapistService.list_all_profiles()
        serializer = TherapistProfileReadSerializer(profiles, many=True)
        return Response(serializer.data)

class MyTherapistProfileView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]
    # Accept both JSON and multipart (for CNIC file upload)
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    @extend_schema(responses=TherapistProfileReadSerializer)
    def get(self, request):
        profile = TherapistService.get_profile_for_user(user=request.user)
        return Response(TherapistProfileReadSerializer(profile).data)

    @extend_schema(request=TherapistProfileUpdateSerializer, responses=TherapistProfileReadSerializer)
    def patch(self, request):
        profile = TherapistService.get_profile_for_user(user=request.user)
        serializer = TherapistProfileUpdateSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated = TherapistService.update_profile(
            therapist=profile, data=dict(serializer.validated_data)
        )
        return Response(TherapistProfileReadSerializer(updated).data)


# ── Certificate ──────────────────────────────────────────────────────────────

class TherapistCertificateView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get(self, request):
        profile = request.user.therapist_profile
        return Response(TherapistCertificateSerializer(profile.certificates.all(), many=True).data)

    def post(self, request):
        profile = request.user.therapist_profile
        serializer = TherapistCertificateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(therapist=profile)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def delete(self, request):
        cert_id = request.data.get("id")
        profile = request.user.therapist_profile
        try:
            obj = TherapistCertificate.objects.get(id=cert_id, therapist=profile)
            obj.delete()
            return Response({"message": "Deleted"})
        except TherapistCertificate.DoesNotExist:
            return Response({"error": "Not found"}, status=404)


class TherapistCertificateDetailView(APIView):
    """PATCH / DELETE a single certificate by id."""
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def patch(self, request, pk):
        profile = request.user.therapist_profile
        try:
            obj = TherapistCertificate.objects.get(id=pk, therapist=profile)
        except TherapistCertificate.DoesNotExist:
            return Response({"error": "Not found"}, status=404)
        serializer = TherapistCertificateSerializer(obj, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        profile = request.user.therapist_profile
        try:
            obj = TherapistCertificate.objects.get(id=pk, therapist=profile)
            obj.delete()
            return Response({"message": "Deleted"})
        except TherapistCertificate.DoesNotExist:
            return Response({"error": "Not found"}, status=404)


# ── Achievement ──────────────────────────────────────────────────────────────

class TherapistAchievementView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get(self, request):
        profile = request.user.therapist_profile
        return Response(TherapistAchievementSerializer(profile.achievements.all(), many=True).data)

    def post(self, request):
        profile = request.user.therapist_profile
        serializer = TherapistAchievementSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(therapist=profile)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def delete(self, request):
        obj_id = request.data.get("id")
        profile = request.user.therapist_profile
        try:
            obj = TherapistAchievement.objects.get(id=obj_id, therapist=profile)
            obj.delete()
            return Response({"message": "Deleted"})
        except TherapistAchievement.DoesNotExist:
            return Response({"error": "Not found"}, status=404)


class TherapistAchievementDetailView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def patch(self, request, pk):
        profile = request.user.therapist_profile
        try:
            obj = TherapistAchievement.objects.get(id=pk, therapist=profile)
        except TherapistAchievement.DoesNotExist:
            return Response({"error": "Not found"}, status=404)
        serializer = TherapistAchievementSerializer(obj, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        profile = request.user.therapist_profile
        try:
            obj = TherapistAchievement.objects.get(id=pk, therapist=profile)
            obj.delete()
            return Response({"message": "Deleted"})
        except TherapistAchievement.DoesNotExist:
            return Response({"error": "Not found"}, status=404)


# ── Education ────────────────────────────────────────────────────────────────

class TherapistEducationView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get(self, request):
        profile = request.user.therapist_profile
        return Response(TherapistEducationSerializer(profile.educations.all(), many=True).data)

    def post(self, request):
        profile = request.user.therapist_profile
        serializer = TherapistEducationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(therapist=profile)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def delete(self, request):
        obj_id = request.data.get("id")
        profile = request.user.therapist_profile
        try:
            obj = TherapistEducation.objects.get(id=obj_id, therapist=profile)
            obj.delete()
            return Response({"message": "Deleted"})
        except TherapistEducation.DoesNotExist:
            return Response({"error": "Not found"}, status=404)


class TherapistEducationDetailView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def patch(self, request, pk):
        profile = request.user.therapist_profile
        try:
            obj = TherapistEducation.objects.get(id=pk, therapist=profile)
        except TherapistEducation.DoesNotExist:
            return Response({"error": "Not found"}, status=404)
        serializer = TherapistEducationSerializer(obj, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        profile = request.user.therapist_profile
        try:
            obj = TherapistEducation.objects.get(id=pk, therapist=profile)
            obj.delete()
            return Response({"message": "Deleted"})
        except TherapistEducation.DoesNotExist:
            return Response({"error": "Not found"}, status=404)


# ── Speciality ───────────────────────────────────────────────────────────────

class TherapistSpecialityView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

    def get(self, request):
        profile = request.user.therapist_profile
        return Response(SpecialitySerializer(profile.specialities.all(), many=True).data)

    def post(self, request):
        profile = request.user.therapist_profile
        name = request.data.get("name", "").strip()
        if not name:
            return Response({"error": "name required"}, status=400)
        speciality, _ = Speciality.objects.get_or_create(name=name)
        profile.specialities.add(speciality)
        return Response({"added": speciality.id, "name": speciality.name})

    def delete(self, request):
        """DELETE with body {id: N} removes single; without id clears all."""
        profile = request.user.therapist_profile
        spec_id = request.data.get("id")
        if spec_id:
            try:
                spec = Speciality.objects.get(id=spec_id)
                profile.specialities.remove(spec)
                return Response({"message": "Removed"})
            except Speciality.DoesNotExist:
                return Response({"error": "Not found"}, status=404)
        profile.specialities.clear()
        return Response({"message": "All specialities removed"})


# ── Language ─────────────────────────────────────────────────────────────────

class TherapistLanguageView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

    def get(self, request):
        profile = request.user.therapist_profile
        return Response(LanguageSerializer(profile.languages.all(), many=True).data)

    def post(self, request):
        profile = request.user.therapist_profile
        name = request.data.get("name", "").strip()
        if not name:
            return Response({"error": "name required"}, status=400)
        language, _ = Language.objects.get_or_create(name=name)
        profile.languages.add(language)
        return Response({"added": language.id, "name": language.name})

    def delete(self, request):
        """DELETE with body {id: N} removes single; without id clears all."""
        profile = request.user.therapist_profile
        lang_id = request.data.get("id")
        if lang_id:
            try:
                lang = Language.objects.get(id=lang_id)
                profile.languages.remove(lang)
                return Response({"message": "Removed"})
            except Language.DoesNotExist:
                return Response({"error": "Not found"}, status=404)
        profile.languages.clear()
        return Response({"message": "All languages removed"})