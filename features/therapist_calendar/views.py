from datetime import date as date_cls

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError

from features.therapists.validators import IsTherapistAccountHolder
from .services import TherapistCalendarService

try:
    from drf_spectacular.utils import extend_schema
except Exception:  # pragma: no cover
    def extend_schema(*args, **kwargs):  # type: ignore
        def decorator(func):
            return func

        return decorator


class CalendarMonthlyView(APIView):
    """
        CalendarMonthlyView -> This endpoint returns appointment counts per day for a month

    """
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

    @extend_schema(responses={"200": {"type": "array"}})
    def get(self, request):
        therapist = request.user.therapist_profile
        try:
            year = int(request.query_params.get("year"))
            month = int(request.query_params.get("month"))
        except Exception:
            raise ValidationError("year and month query params are required integers")

        data = TherapistCalendarService.monthly_aggregation(
            therapist=therapist, year=year, month=month
        )
        return Response({"year": year, "month": month, "data": data})


class CalendarDateView(APIView):
    """
        CalendarDateView -> This endpoint returns all appointments for a specific date.
        GET /api/calendar/date/2026-03-05
        date_str = "2026-03-05"
    """
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

    @extend_schema(responses={"200": {"type": "array"}})
    def get(self, request, date_str: str):
        therapist = request.user.therapist_profile
        try:
            y, m, d = [int(x) for x in date_str.split("-")]
            date_obj = date_cls(y, m, d)
        except Exception:
            raise ValidationError("date must be YYYY-MM-DD")

        data = TherapistCalendarService.appointments_for_date(
            therapist=therapist, date_obj=date_obj
        )
        return Response({"date": date_str, "data": data})

