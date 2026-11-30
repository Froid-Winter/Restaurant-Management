from rest_framework import serializers
from orders.models import MealItem


class MealItemSerializer(serializers.ModelSerializer):
    quantity = serializers.IntegerField(min_value=1, default=1)

    class Meta:
        model = MealItem
        fields = '__all__'
