from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from features.therapists.validators import IsTherapistAccountHolder
from .services import TherapistPatientsService

try:
    from drf_spectacular.utils import extend_schema
except Exception:  # pragma: no cover
    def extend_schema(*args, **kwargs):  # type: ignore
        def decorator(func):
            return func

        return decorator


class PatientsListView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

    @extend_schema(responses={"200": {"type": "array"}})
    def get(self, request):
        therapist = request.user.therapist_profile
        search = request.query_params.get("search")
        data = TherapistPatientsService.list_patients(therapist=therapist, search=search)
        return Response({"data": data})


class PatientDetailView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

    @extend_schema(responses={"200": {"type": "object"}})
    def get(self, request, id: int):
        therapist = request.user.therapist_profile
        data = TherapistPatientsService.patient_detail(
            therapist=therapist, patient_id=id
        )
        return Response(data)

