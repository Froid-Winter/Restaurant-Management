from django.db import transaction
from rest_framework import generics, serializers, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.permissions import HasEmployee, IsChef, IsWaiter
from api.serializers.order_serializer import OrderSerializer
from billing.models import Bill
from billing.services import sync_bill_for_order
from orders.models import Order


class OrderListCreateAPIView(generics.ListCreateAPIView):

    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, HasEmployee]

    def get_queryset(self):
        return Order.objects.filter(
            table__branch=self.request.user.employee.branch
        )

    def perform_create(self, serializer):
        employee = self.request.user.employee
        table = serializer.validated_data.get("table")
        if table.branch != employee.branch:
            raise serializers.ValidationError(
                {"table": "Table does not belong to your branch."}
            )

        waiter = serializer.validated_data.get("waiter")
        if waiter is None:
            waiter = employee
        elif waiter.branch != employee.branch:
            raise serializers.ValidationError(
                {"waiter": "Waiter does not belong to your branch."}
            )

        with transaction.atomic():
            order = serializer.save(waiter=waiter)
            if table.status != "occupied":
                table.status = "occupied"
                table.save(update_fields=["status"])
            return order


class OrderStatusUpdateAPIView(generics.UpdateAPIView):

    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsWaiter]

    def get_queryset(self):
        return Order.objects.filter(
            table__branch=self.request.user.employee.branch
        )

    VALID_STATUSES = [
        "pending",
        "preparing",
        "served",
        "completed",
    ]

    def patch(self, request, *args, **kwargs):
        order = self.get_object()
        new_status = request.data.get("status")

        if new_status not in self.VALID_STATUSES:
            return Response(
                {"error": "Invalid status"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            serializer = self.get_serializer(
                order,
                data={"status": new_status},
                partial=True,
            )
            serializer.is_valid(raise_exception=True)
            self.perform_update(serializer)

            if new_status in ("served", "completed"):
                sync_bill_for_order(order)

            if new_status == "completed":
                bill = Bill.objects.filter(order=order).first()
                if bill is None or bill.paid:
                    has_active_orders = Order.objects.filter(
                        table=order.table,
                    ).exclude(status="completed").exists()
                    if not has_active_orders and order.table.status != "available":
                        order.table.status = "available"
                        order.table.save(update_fields=["status"])

        return Response(serializer.data)


class KitchenOrderListAPIView(generics.ListAPIView):

    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsChef]

    def get_queryset(self):
        return Order.objects.filter(
            table__branch=self.request.user.employee.branch,
            status__in=["pending", "preparing"],
        )


class KitchenOrderStatusUpdateAPIView(generics.UpdateAPIView):

    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsChef]

    ALLOWED_TRANSITIONS = {
        "pending": "preparing",
        "preparing": "served",
    }

    def get_queryset(self):
        return Order.objects.filter(
            table__branch=self.request.user.employee.branch,
            status__in=["pending", "preparing"],
        )

    def patch(self, request, *args, **kwargs):
        order = self.get_object()
        new_status = request.data.get("status")
        expected = self.ALLOWED_TRANSITIONS.get(order.status)

        if new_status != expected:
            return Response(
                {
                    "error": (
                        f"Invalid transition from '{order.status}' to "
                        f"'{new_status}'. Expected '{expected}'."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            serializer = self.get_serializer(
                order,
                data={"status": new_status},
                partial=True,
            )
            serializer.is_valid(raise_exception=True)
            self.perform_update(serializer)

            if new_status == "served":
                sync_bill_for_order(order)

        return Response(serializer.data)
