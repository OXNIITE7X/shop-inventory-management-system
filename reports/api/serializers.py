from rest_framework import serializers
from inventory.api.serializers import ProductSerializer


class ReportSummarySerializer(serializers.Serializer):
    stock_value = serializers.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    low_stock_products = ProductSerializer(many=True)

    sales = serializers.DictField()