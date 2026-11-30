from decimal import Decimal

from django.db import transaction
from rest_framework import generics, serializers
from rest_framework.permissions import IsAuthenticated

from accounts.permissions import HasEmployee
from api.serializers.payment_serializer import PaymentSerializer
from billing.models import Bill, Payment
from orders.models import Order


class PaymentCreateAPIView(generics.CreateAPIView):
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated, HasEmployee]

    def get_queryset(self):
        return Payment.objects.filter(
            bill__order__table__branch=self.request.user.employee.branch
        )

    def perform_create(self, serializer):
        requested_bill = serializer.validated_data["bill"]
        amount = serializer.validated_data["amount"]

        if amount <= Decimal("0.00"):
            raise serializers.ValidationError(
                {"amount": "Payment amount must be greater than zero."}
            )

        with transaction.atomic():
            bill = (
                Bill.objects.select_for_update()
                .select_related("order", "order__table")
                .get(pk=requested_bill.pk)
            )

            if bill.order.table.branch != self.request.user.employee.branch:
                raise serializers.ValidationError(
                    {"bill": "Bill does not belong to your branch."}
                )

            if bill.paid:
                raise serializers.ValidationError(
                    {"bill": "This bill has already been paid."}
                )

            if amount < bill.total_amount:
                raise serializers.ValidationError(
                    {"amount": "Payment amount does not cover the bill total."}
                )

            serializer.save()

            bill.paid = True
            bill.save(update_fields=["paid"])

            order = bill.order
            if order.status != "completed":
                order.status = "completed"
                order.save(update_fields=["status"])

            table = order.table
            has_active_orders = Order.objects.filter(table=table).exclude(
                status="completed"
            ).exists()
            if not has_active_orders and table.status != "available":
                table.status = "available"
                table.save(update_fields=["status"])
