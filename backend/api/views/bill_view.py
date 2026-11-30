from rest_framework import generics, serializers, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.permissions import HasEmployee
from api.serializers.bill_serializer import BillSerializer
from billing.models import Bill
from billing.services import sync_bill_for_order


class BillListCreateAPIView(generics.ListCreateAPIView):

    serializer_class = BillSerializer
    permission_classes = [IsAuthenticated, HasEmployee]

    def get_queryset(self):
        return (
            Bill.objects.filter(
                order__table__branch=self.request.user.employee.branch
            )
            .prefetch_related("items", "items__menu_item")
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        order = serializer.validated_data["order"]
        if order.table.branch != request.user.employee.branch:
            raise serializers.ValidationError(
                {"order": "Order does not belong to your branch."}
            )
        if Bill.objects.filter(order=order).exists():
            raise serializers.ValidationError(
                {"order": "A bill already exists for this order."}
            )

        if "total_amount" in serializer.validated_data:
            bill = serializer.save()
        else:
            bill = sync_bill_for_order(order, create_if_empty=True)

        output = self.get_serializer(bill)
        return Response(output.data, status=status.HTTP_201_CREATED)


# Backwards-compatible alias
BillListAPIView = BillListCreateAPIView
