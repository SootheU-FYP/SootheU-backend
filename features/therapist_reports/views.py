from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from features.therapists.validators import IsTherapistAccountHolder
from .services import TherapistReportsService

try:
    from drf_spectacular.utils import extend_schema
except Exception:  # pragma: no cover
    def extend_schema(*args, **kwargs):  # type: ignore
        def decorator(func):
            return func

        return decorator


class ReportsView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

    @extend_schema(responses={"200": {"type": "array"}})
    def get(self, request):
        therapist = request.user.therapist_profile
        group_by = request.query_params.get("group_by", "week")
        data = TherapistReportsService.report(therapist=therapist, group_by=group_by)
        return Response({"group_by": group_by, "data": data})

