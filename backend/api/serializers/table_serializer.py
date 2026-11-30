from rest_framework import serializers
from branches.models import Table


class TableSerializer(serializers.ModelSerializer):

    class Meta:
        model = Table
        fields = '__all__'