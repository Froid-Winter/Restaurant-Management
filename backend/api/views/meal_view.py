from rest_framework import generics, serializers
from rest_framework.permissions import IsAuthenticated

from accounts.permissions import HasEmployee
from api.serializers.meal_serializer import MealSerializer
from orders.models import Meal


class MealListCreateAPIView(generics.ListCreateAPIView):

    serializer_class = MealSerializer
    permission_classes = [IsAuthenticated, HasEmployee]

    def get_queryset(self):
        return Meal.objects.filter(
            order__table__branch=self.request.user.employee.branch
        )

    def perform_create(self, serializer):
        branch = self.request.user.employee.branch
        order = serializer.validated_data["order"]
        seat = serializer.validated_data["seat"]

        if order.table.branch != branch:
            raise serializers.ValidationError(
                {"order": "Order does not belong to your branch."}
            )
        if seat.table != order.table:
            raise serializers.ValidationError(
                {"seat": "Seat does not belong to the order's table."}
            )
        serializer.save()
