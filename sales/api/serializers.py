from rest_framework import serializers

from sales.models import Sale
from sales.services import record_sale


class SaleSerializer(serializers.ModelSerializer):
    number = serializers.ReadOnlyField()
    total = serializers.ReadOnlyField()

    class Meta:
        model = Sale
        fields = [
            'id',
            'number',
            'product',
            'quantity',
            'unit_price',
            'total',
            'created_by',
            'created_at',
            'status',
            'cancelled_by',
            'cancelled_at',
        ]

        read_only_fields = [
            'id',
            'number',
            'unit_price',
            'total',
            'created_by',
            'created_at',
            'status',
            'cancelled_by',
            'cancelled_at',
        ]

    def create(self, validated_data):
        request = self.context['request']

        return record_sale(
            product=validated_data['product'],
            quantity=validated_data['quantity'],
            created_by=request.user
        )