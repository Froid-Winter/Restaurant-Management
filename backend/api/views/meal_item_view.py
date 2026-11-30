from rest_framework import generics, serializers
from rest_framework.permissions import IsAuthenticated

from accounts.permissions import HasEmployee
from api.serializers.meal_item_serializer import MealItemSerializer
from billing.models import Bill
from billing.services import sync_bill_for_order
from orders.models import MealItem


class MealItemListCreateAPIView(generics.ListCreateAPIView):

    serializer_class = MealItemSerializer
    permission_classes = [IsAuthenticated, HasEmployee]

    def get_queryset(self):
        return MealItem.objects.filter(
            meal__order__table__branch=self.request.user.employee.branch
        )

    def perform_create(self, serializer):
        branch = self.request.user.employee.branch
        meal = serializer.validated_data["meal"]
        menu_item = serializer.validated_data["menu_item"]

        if meal.order.table.branch != branch:
            raise serializers.ValidationError(
                {"meal": "Meal does not belong to your branch."}
            )
        if menu_item.section.menu.branch != branch:
            raise serializers.ValidationError(
                {"menu_item": "Menu item does not belong to your branch."}
            )
        if not menu_item.available:
            raise serializers.ValidationError(
                {"menu_item": f"'{menu_item.name}' is currently unavailable."}
            )

        meal_item = serializer.save()

        # Keep an existing unpaid bill in sync if items are added later.
        if Bill.objects.filter(order=meal.order, paid=False).exists():
            sync_bill_for_order(meal.order)

        return meal_item
