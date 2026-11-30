from django.db import transaction
from django.db.models import F, Sum
from django.db.models.functions import TruncDate
from rest_framework import generics, serializers, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import HasEmployee
from api.utils import parse_date_range, parse_query_datetime
from inventory.models import (
    InventoryItem,
    InventoryTransaction,
    MenuItemRecipe,
    Supplier,
    SupplierOrder,
    SupplierOrderItem,
)
from inventory.serializers import (
    InventoryItemSerializer,
    InventoryTransactionSerializer,
    MenuItemRecipeSerializer,
    SupplierOrderSerializer,
    SupplierSerializer,
)


class InventoryItemListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = InventoryItemSerializer
    permission_classes = [IsAuthenticated, HasEmployee]

    def get_queryset(self):
        qs = InventoryItem.objects.filter(
            branch=self.request.user.employee.branch,
        )
        low_stock = self.request.query_params.get('low_stock')
        if low_stock and low_stock.lower() == 'true':
            qs = qs.filter(quantity_on_hand__lte=F('low_stock_threshold'))
        return qs

    def perform_create(self, serializer):
        serializer.save(branch=self.request.user.employee.branch)


class InventoryItemRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = InventoryItemSerializer
    permission_classes = [IsAuthenticated, HasEmployee]

    def get_queryset(self):
        return InventoryItem.objects.filter(
            branch=self.request.user.employee.branch,
        )


class LowStockListAPIView(generics.ListAPIView):
    serializer_class = InventoryItemSerializer
    permission_classes = [IsAuthenticated, HasEmployee]

    def get_queryset(self):
        return InventoryItem.objects.filter(
            branch=self.request.user.employee.branch,
            quantity_on_hand__lte=F('low_stock_threshold'),
        )


class MenuItemRecipeListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = MenuItemRecipeSerializer
    permission_classes = [IsAuthenticated, HasEmployee]

    def get_queryset(self):
        branch = self.request.user.employee.branch
        return MenuItemRecipe.objects.filter(
            inventory_item__branch=branch,
        )

    def perform_create(self, serializer):
        branch = self.request.user.employee.branch
        inventory_item = serializer.validated_data['inventory_item']
        menu_item = serializer.validated_data['menu_item']
        if inventory_item.branch != branch:
            raise serializers.ValidationError(
                {"inventory_item": "Inventory item does not belong to your branch."}
            )
        if menu_item.section.menu.branch != branch:
            raise serializers.ValidationError(
                {"menu_item": "Menu item does not belong to your branch."}
            )
        serializer.save()


class MenuItemRecipeDestroyAPIView(generics.DestroyAPIView):
    permission_classes = [IsAuthenticated, HasEmployee]

    def get_queryset(self):
        branch = self.request.user.employee.branch
        return MenuItemRecipe.objects.filter(
            inventory_item__branch=branch,
        )


class InventoryTransactionListAPIView(generics.ListAPIView):
    serializer_class = InventoryTransactionSerializer
    permission_classes = [IsAuthenticated, HasEmployee]

    def get_queryset(self):
        branch = self.request.user.employee.branch
        qs = InventoryTransaction.objects.filter(
            inventory_item__branch=branch,
        )

        transaction_type = self.request.query_params.get('transaction_type')
        reference_type = self.request.query_params.get('reference_type')
        start = self.request.query_params.get('start')
        end = self.request.query_params.get('end')

        if transaction_type:
            qs = qs.filter(transaction_type=transaction_type.upper())
        if reference_type:
            qs = qs.filter(reference_type=reference_type)
        if start:
            qs = qs.filter(created_at__gte=parse_query_datetime(start, param_name='start'))
        if end:
            qs = qs.filter(
                created_at__lt=parse_query_datetime(
                    end, param_name='end', end_of_day_for_date_only=True
                )
            )

        return qs


class InventoryTransactionCreateAPIView(generics.CreateAPIView):
    serializer_class = InventoryTransactionSerializer
    permission_classes = [IsAuthenticated, HasEmployee]

    def get_queryset(self):
        return InventoryTransaction.objects.filter(
            inventory_item__branch=self.request.user.employee.branch,
        )

    def perform_create(self, serializer):
        branch = self.request.user.employee.branch
        requested_item = serializer.validated_data['inventory_item']
        if requested_item.branch != branch:
            raise serializers.ValidationError(
                {"inventory_item": "Inventory item does not belong to your branch."}
            )

        transaction_type = serializer.validated_data['transaction_type']
        quantity = serializer.validated_data['quantity']

        with transaction.atomic():
            item = InventoryItem.objects.select_for_update().get(pk=requested_item.pk)
            if transaction_type == 'OUT' and item.quantity_on_hand < quantity:
                raise serializers.ValidationError(
                    {"quantity": f"Insufficient stock for '{item.name}' (on hand: {item.quantity_on_hand})."}
                )

            serializer.save(created_by=self.request.user.employee)
            if transaction_type == 'IN':
                item.quantity_on_hand += quantity
            else:
                item.quantity_on_hand -= quantity
            item.save(update_fields=['quantity_on_hand'])


class SupplierListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = SupplierSerializer
    permission_classes = [IsAuthenticated, HasEmployee]

    def get_queryset(self):
        return Supplier.objects.filter(
            branch=self.request.user.employee.branch,
        )

    def perform_create(self, serializer):
        serializer.save(branch=self.request.user.employee.branch)


class SupplierRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = SupplierSerializer
    permission_classes = [IsAuthenticated, HasEmployee]

    def get_queryset(self):
        return Supplier.objects.filter(
            branch=self.request.user.employee.branch,
        )


class SupplierOrderListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = SupplierOrderSerializer
    permission_classes = [IsAuthenticated, HasEmployee]

    def get_queryset(self):
        branch = self.request.user.employee.branch
        return SupplierOrder.objects.filter(
            supplier__branch=branch,
        ).prefetch_related('items')

    def perform_create(self, serializer):
        supplier = serializer.validated_data['supplier']
        if supplier.branch != self.request.user.employee.branch:
            raise serializers.ValidationError(
                {"supplier": "Supplier does not belong to your branch."}
            )
        serializer.save(created_by=self.request.user.employee)


class SupplierOrderRetrieveAPIView(generics.RetrieveAPIView):
    serializer_class = SupplierOrderSerializer
    permission_classes = [IsAuthenticated, HasEmployee]

    def get_queryset(self):
        branch = self.request.user.employee.branch
        return SupplierOrder.objects.filter(
            supplier__branch=branch,
        ).prefetch_related('items')


class SupplierOrderReceiveAPIView(APIView):
    permission_classes = [IsAuthenticated, HasEmployee]

    def post(self, request, pk):
        branch = request.user.employee.branch
        with transaction.atomic():
            try:
                order = SupplierOrder.objects.select_for_update().get(
                    pk=pk,
                    supplier__branch=branch,
                    status__in=['pending', 'ordered'],
                )
            except SupplierOrder.DoesNotExist:
                return Response(
                    {"error": "Order not found or already received/cancelled"},
                    status=status.HTTP_404_NOT_FOUND,
                )

            items = SupplierOrderItem.objects.filter(
                supplier_order=order
            ).select_related('inventory_item')

            for item in items:
                inv_item = InventoryItem.objects.select_for_update().get(
                    pk=item.inventory_item_id
                )
                InventoryTransaction.objects.create(
                    inventory_item=inv_item,
                    transaction_type='IN',
                    quantity=item.quantity,
                    reference_type='purchase',
                    reference_id=order.id,
                    notes=f"Received from supplier order #{order.id}",
                    created_by=request.user.employee,
                )
                inv_item.quantity_on_hand += item.quantity
                inv_item.save(update_fields=['quantity_on_hand'])

            order.status = 'received'
            order.save(update_fields=['status'])

        return Response({"message": f"Supplier order #{order.id} received successfully"})


class DailyConsumptionReportAPIView(APIView):
    permission_classes = [IsAuthenticated, HasEmployee]

    def get(self, request):
        branch = request.user.employee.branch
        start, end = parse_date_range(request)

        daily = (
            InventoryTransaction.objects.filter(
                inventory_item__branch=branch,
                transaction_type='OUT',
                reference_type='consumption',
                created_at__gte=start,
                created_at__lt=end,
            )
            .annotate(date=TruncDate('created_at'))
            .values('date', 'inventory_item__name', 'inventory_item__unit')
            .annotate(total_consumed=Sum('quantity'))
            .order_by('date', '-total_consumed')
        )

        result = {}
        for entry in daily:
            date_str = str(entry['date'])
            if date_str not in result:
                result[date_str] = []
            result[date_str].append({
                'item': entry['inventory_item__name'],
                'unit': entry['inventory_item__unit'],
                'quantity': float(entry['total_consumed']),
            })

        return Response({
            'start': start.isoformat(),
            'end': end.isoformat(),
            'consumption': result,
        })
