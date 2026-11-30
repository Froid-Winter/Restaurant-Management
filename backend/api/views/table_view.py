from django.utils import timezone
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import HasEmployee
from api.serializers.table_serializer import TableSerializer
from api.utils import parse_query_datetime
from branches.models import Table
from reservations.models import Reservation


class TableListAPIView(generics.ListAPIView):

    serializer_class = TableSerializer
    permission_classes = [IsAuthenticated, HasEmployee]

    def get_queryset(self):
        return Table.objects.filter(
            branch=self.request.user.employee.branch
        )


class AvailableTableAPIView(APIView):
    permission_classes = [IsAuthenticated, HasEmployee]

    def get(self, request):
        reservation_time_raw = request.GET.get("reservation_time")
        if not reservation_time_raw:
            return Response(
                {"error": "reservation_time query parameter is required"},
                status=400,
            )

        target_dt = parse_query_datetime(reservation_time_raw, param_name="reservation_time")
        target_date = timezone.localtime(target_dt).date()
        branch = request.user.employee.branch

        reserved_tables = Reservation.objects.filter(
            reservation_time__date=target_date,
            status__in=["reserved", "checked_in"],
            table__branch=branch,
        ).values_list("table_id", flat=True)

        tables = Table.objects.filter(branch=branch).exclude(id__in=reserved_tables)
        if target_date == timezone.localdate():
            tables = tables.exclude(status="occupied")

        serializer = TableSerializer(tables, many=True)
        return Response(serializer.data)
