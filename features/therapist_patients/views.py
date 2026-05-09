from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from features.therapists.validators import IsTherapistAccountHolder
from .services import TherapistPatientsService
from .serializers import PatientBannerSerializer, PatientDetailSerializer

try:
    from drf_spectacular.utils import extend_schema
except Exception:  # pragma: no cover
    def extend_schema(*args, **kwargs):  # type: ignore
        def decorator(func):
            return func

        return decorator


# class PatientsListView(APIView):
#     permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

#     @extend_schema(responses={"200": {"type": "array"}})
#     def get(self, request):
#         therapist = request.user.therapist_profile
#         search = request.query_params.get("search")
#         data = TherapistPatientsService.list_clients(therapist=therapist, search=search)
#         return Response({"data": data})

class PatientsListView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

    def get(self, request):
        therapist = request.user.therapist_profile
        try:
            limit = int(request.query_params.get("limit", 10))
            offset = int(request.query_params.get("offset", 0))
        except (TypeError, ValueError):
            return Response({
                "detail": "limit and offset must be integers",
            }, status=status.HTTP_400_BAD_REQUEST)
        if limit < 1 or limit > 100:
            return Response(
                {"detail": "limit must be between 1 and 100"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if offset < 0:
            return Response(
                {"detail": "offset must be >= 0"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        data = TherapistPatientsService.list_clients(
            therapist=therapist,
            limit=limit,
            offset=offset,
        )
        serializer = PatientBannerSerializer(instance=data, many=True)
        return Response(
            {
                "limit": limit,
                "offset": offset,
                "count": len(serializer.data),
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )

class PatientDetailView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

    @extend_schema(responses={"200": {"type": "object"}})
    def get(self, request, id: int):
        therapist = request.user.therapist_profile
        data = TherapistPatientsService.client_detail(
            therapist=therapist, client_id=id
        )
        serializer = PatientDetailSerializer(instance=data)
        return Response(serializer.data, status=status.HTTP_200_OK)

