from django.db import transaction
from rest_framework import generics, serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsReceptionist
from api.serializers.reservation_serializer import ReservationSerializer
from reservations.models import Reservation


class ReservationListCreateAPIView(generics.ListCreateAPIView):

    serializer_class = ReservationSerializer
    permission_classes = [IsAuthenticated, IsReceptionist]

    def get_queryset(self):
        return Reservation.objects.filter(
            table__branch=self.request.user.employee.branch
        )

    def perform_create(self, serializer):
        table = serializer.validated_data.get("table")
        if table.branch != self.request.user.employee.branch:
            raise serializers.ValidationError(
                {"table": "Table does not belong to your branch."}
            )
        serializer.save()


class ReservationCheckInAPIView(APIView):

    permission_classes = [IsAuthenticated, IsReceptionist]

    def post(self, request, pk):
        with transaction.atomic():
            try:
                reservation = (
                    Reservation.objects.select_for_update()
                    .select_related("table")
                    .get(pk=pk, table__branch=request.user.employee.branch)
                )
            except Reservation.DoesNotExist:
                return Response({"error": "Reservation not found"}, status=404)

            if reservation.status == "checked_in":
                return Response({"error": "Customer already checked in"}, status=400)

            if reservation.status == "cancelled":
                return Response({"error": "Cannot check in a cancelled reservation"}, status=400)

            if reservation.table.status == "occupied":
                return Response({"error": "Table is already occupied"}, status=400)

            reservation.status = "checked_in"
            reservation.save(update_fields=["status"])

            reservation.table.status = "occupied"
            reservation.table.save(update_fields=["status"])

        return Response({"message": "Customer checked in successfully"})


class ReservationCancelAPIView(APIView):

    permission_classes = [IsAuthenticated, IsReceptionist]

    def post(self, request, pk):
        with transaction.atomic():
            try:
                reservation = (
                    Reservation.objects.select_for_update()
                    .select_related("table")
                    .get(pk=pk, table__branch=request.user.employee.branch)
                )
            except Reservation.DoesNotExist:
                return Response({"error": "Reservation not found"}, status=404)

            if reservation.status == "cancelled":
                return Response({"error": "Reservation already cancelled"}, status=400)

            if reservation.status == "checked_in":
                return Response({"error": "Cannot cancel a checked-in reservation"}, status=400)

            reservation.status = "cancelled"
            reservation.save(update_fields=["status"])

            if reservation.table.status == "reserved":
                has_other_reserved = Reservation.objects.filter(
                    table=reservation.table,
                    status="reserved",
                ).exists()
                if not has_other_reserved:
                    reservation.table.status = "available"
                    reservation.table.save(update_fields=["status"])

        return Response({"message": "Reservation cancelled successfully"})
