from rest_framework import serializers
from orders.models import Meal


class MealSerializer(serializers.ModelSerializer):

    class Meta:
        model = Meal
        fields = '__all__'