from rest_framework import serializers
from billing.models import Bill, BillItem


class BillItemSerializer(serializers.ModelSerializer):
    menu_item_name = serializers.CharField(source="menu_item.name", read_only=True)

    class Meta:
        model = BillItem
        fields = ["id", "menu_item", "menu_item_name", "quantity", "subtotal"]


class BillSerializer(serializers.ModelSerializer):
    items = BillItemSerializer(many=True, read_only=True)
    total_amount = serializers.DecimalField(
        max_digits=10, decimal_places=2, required=False
    )

    class Meta:
        model = Bill
        fields = ["id", "order", "total_amount", "paid", "items"]
        read_only_fields = ["paid", "items"]
