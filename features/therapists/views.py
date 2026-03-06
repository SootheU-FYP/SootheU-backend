from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .validators import IsTherapistAccountHolder
from .serializers import TherapistProfileReadSerializer, TherapistProfileUpdateSerializer
from .services import TherapistService

try:
    from drf_spectacular.utils import extend_schema
except Exception:  # pragma: no cover
    def extend_schema(*args, **kwargs):  # type: ignore
        def decorator(func):
            return func

        return decorator


class MyTherapistProfileView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

    @extend_schema(responses=TherapistProfileReadSerializer)
    def get(self, request):
        profile = TherapistService.get_profile_for_user(user=request.user)
        return Response(TherapistProfileReadSerializer(profile).data)

    @extend_schema(request=TherapistProfileUpdateSerializer, responses=TherapistProfileReadSerializer)
    def patch(self, request):
        profile = TherapistService.get_profile_for_user(user=request.user)
        serializer = TherapistProfileUpdateSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated = TherapistService.update_profile(therapist=profile, data=dict(serializer.validated_data))
        return Response(TherapistProfileReadSerializer(updated).data)
