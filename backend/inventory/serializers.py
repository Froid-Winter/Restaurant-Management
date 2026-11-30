from decimal import Decimal

from django.db import transaction
from rest_framework import serializers

from inventory.models import (
    InventoryItem,
    InventoryTransaction,
    MenuItemRecipe,
    Supplier,
    SupplierOrder,
    SupplierOrderItem,
)


class InventoryItemSerializer(serializers.ModelSerializer):

    is_low_stock = serializers.SerializerMethodField()

    class Meta:
        model = InventoryItem
        fields = [
            'id', 'name', 'description', 'unit', 'quantity_on_hand',
            'low_stock_threshold', 'branch', 'is_low_stock',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['branch', 'created_at', 'updated_at', 'is_low_stock']

    def get_is_low_stock(self, obj):
        return obj.quantity_on_hand <= obj.low_stock_threshold


class MenuItemRecipeSerializer(serializers.ModelSerializer):

    menu_item_name = serializers.CharField(source='menu_item.name', read_only=True)
    inventory_item_name = serializers.CharField(source='inventory_item.name', read_only=True)
    inventory_item_unit = serializers.CharField(source='inventory_item.unit', read_only=True)
    quantity_per_serving = serializers.DecimalField(
        max_digits=10, decimal_places=3, min_value=Decimal('0.001')
    )

    class Meta:
        model = MenuItemRecipe
        fields = [
            'id', 'menu_item', 'menu_item_name',
            'inventory_item', 'inventory_item_name', 'inventory_item_unit',
            'quantity_per_serving',
        ]


class InventoryTransactionSerializer(serializers.ModelSerializer):

    inventory_item_name = serializers.CharField(source='inventory_item.name', read_only=True)
    created_by_name = serializers.SerializerMethodField()
    quantity = serializers.DecimalField(
        max_digits=10, decimal_places=3, min_value=Decimal('0.001')
    )

    class Meta:
        model = InventoryTransaction
        fields = [
            'id', 'inventory_item', 'inventory_item_name',
            'transaction_type', 'quantity', 'reference_type',
            'reference_id', 'notes', 'created_at', 'created_by',
            'created_by_name',
        ]
        read_only_fields = ['created_at', 'created_by', 'created_by_name']

    def get_created_by_name(self, obj):
        if obj.created_by:
            return obj.created_by.user.username
        return None


class SupplierSerializer(serializers.ModelSerializer):

    class Meta:
        model = Supplier
        fields = '__all__'
        read_only_fields = ['branch']


class SupplierOrderItemSerializer(serializers.ModelSerializer):

    inventory_item_name = serializers.CharField(source='inventory_item.name', read_only=True)
    quantity = serializers.DecimalField(
        max_digits=10, decimal_places=3, min_value=Decimal('0.001')
    )
    unit_price = serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=Decimal('0.00')
    )
    total_price = serializers.DecimalField(
        max_digits=10, decimal_places=2, required=False
    )

    class Meta:
        model = SupplierOrderItem
        fields = [
            'id', 'inventory_item', 'inventory_item_name',
            'quantity', 'unit_price', 'total_price',
        ]


class SupplierOrderSerializer(serializers.ModelSerializer):

    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    created_by_name = serializers.SerializerMethodField()
    items = SupplierOrderItemSerializer(many=True, required=False)

    class Meta:
        model = SupplierOrder
        fields = [
            'id', 'supplier', 'supplier_name', 'order_date',
            'status', 'notes', 'created_at', 'created_by',
            'created_by_name', 'items',
        ]
        read_only_fields = ['created_at', 'created_by', 'created_by_name']

    def get_created_by_name(self, obj):
        if obj.created_by:
            return obj.created_by.user.username
        return None

    def validate(self, data):
        supplier = data.get('supplier')
        items_data = data.get('items', [])
        for item in items_data:
            inv_item = item['inventory_item']
            if supplier and inv_item.branch != supplier.branch:
                raise serializers.ValidationError(
                    {"items": f"Inventory item '{inv_item.name}' does not belong to the supplier's branch."}
                )
        return data

    def create(self, validated_data):
        items_data = validated_data.pop('items', [])
        with transaction.atomic():
            order = SupplierOrder.objects.create(**validated_data)
            for item_data in items_data:
                qty = item_data['quantity']
                unit_price = item_data['unit_price']
                total_price = item_data.get('total_price')
                if total_price is None:
                    total_price = (qty * unit_price).quantize(Decimal('0.01'))
                SupplierOrderItem.objects.create(
                    supplier_order=order,
                    inventory_item=item_data['inventory_item'],
                    quantity=qty,
                    unit_price=unit_price,
                    total_price=total_price,
                )
        return order
