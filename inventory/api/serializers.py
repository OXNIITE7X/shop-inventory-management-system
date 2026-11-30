from rest_framework import serializers
from django.core.exceptions import ValidationError

from inventory.models import Product
from inventory.services import create_product, update_product
from inventory.models import StockMovement

class ProductSerializer(serializers.ModelSerializer):

    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'category',
            'unit_price',
            'quantity',
            'reorder_level',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'is_active',
            'created_at',
            'updated_at',
        ]

    def get_fields(self):
        fields = super().get_fields()

        # Quantity can only be supplied when creating a product.
        if self.instance is not None:
            fields['quantity'].read_only = True

        return fields

    def create(self, validated_data):
        request = self.context.get('request')

        try:
            return create_product(
                **validated_data,
                created_by=request.user
            )
        except ValidationError as error:
            raise serializers.ValidationError(error.messages)

    def update(self, instance, validated_data):
        data = {
            'name': validated_data.get('name', instance.name),
            'category': validated_data.get('category', instance.category),
            'unit_price': validated_data.get('unit_price', instance.unit_price),
            'reorder_level': validated_data.get(
                'reorder_level', instance.reorder_level
            ),
        }

        try:
            return update_product(
                product=instance,
                **data
            )
        except ValidationError as error:
            raise serializers.ValidationError(error.messages)

class StockMovementSerializer(serializers.ModelSerializer):

    class Meta:
        model = StockMovement
        fields = [
            'id',
            'product',
            'change',
            'reason',
            'note',
            'created_by',
            'created_at',
            'sale',
        ]

        read_only_fields = fields