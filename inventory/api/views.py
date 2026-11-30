from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from django.core.exceptions import ValidationError

from accounts.permissions import IsManagerOrReadOnly

from inventory.models import Product
from inventory.models import StockMovement

from inventory.exceptions import StockError, StateConflictError

from inventory.services import (
    archive_product,
    restore_product,
    delete_product,
    receive_stock,
    adjust_stock,
)

from .serializers import (
    ProductSerializer,
    StockMovementSerializer,
)


class StockOperationSerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=1)
    note = serializers.CharField(required=False, allow_blank=True)


class StockAdjustmentSerializer(serializers.Serializer):
    new_quantity = serializers.IntegerField(min_value=0)
    reason = serializers.CharField()
    note = serializers.CharField(required=False, allow_blank=True)


class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [IsManagerOrReadOnly]
    queryset = Product.objects.all()

    def get_queryset(self):
        user = self.request.user

        if user.groups.filter(name='Manager').exists():
            return Product.objects.all()

        return Product.objects.filter(is_active=True)

    def get_serializer_class(self):
        if self.action == 'receive':
            return StockOperationSerializer

        if self.action == 'adjust':
            return StockAdjustmentSerializer

        return ProductSerializer

    def handle_service_error(self, error):
        if isinstance(error, StateConflictError):
            return Response(
                {'detail': str(error)},
                status=status.HTTP_409_CONFLICT
            )

        if isinstance(error, StockError):
            return Response(
                {error.field: str(error)},
                status=status.HTTP_400_BAD_REQUEST
            )

        if isinstance(error, ValidationError):
            return Response(
                {'detail': error.messages},
                status=status.HTTP_400_BAD_REQUEST
            )

        raise error

    def destroy(self, request, *args, **kwargs):
        product = self.get_object()

        try:
            delete_product(product)
        except (StockError, StateConflictError, ValidationError) as error:
            return self.handle_service_error(error)

        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=['post'])
    def archive(self, request, pk=None):
        product = self.get_object()

        try:
            archive_product(product)
        except (StockError, StateConflictError, ValidationError) as error:
            return self.handle_service_error(error)

        return Response({
            'detail': 'Product archived successfully.'
        })

    @action(detail=True, methods=['post'])
    def restore(self, request, pk=None):
        product = self.get_object()

        try:
            restore_product(product)
        except (StockError, StateConflictError, ValidationError) as error:
            return self.handle_service_error(error)

        return Response({
            'detail': 'Product restored successfully.'
        })

    @action(detail=True, methods=['post'])
    def receive(self, request, pk=None):
        product = self.get_object()
        serializer = StockOperationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            receive_stock(
                product=product,
                quantity=serializer.validated_data['quantity'],
                created_by=request.user,
                note=serializer.validated_data.get('note', '')
            )
        except (StockError, StateConflictError, ValidationError) as error:
            return self.handle_service_error(error)

        return Response({
            'detail': 'Stock received successfully.'
        })

    @action(detail=True, methods=['post'])
    def adjust(self, request, pk=None):
        product = self.get_object()
        serializer = StockAdjustmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            adjust_stock(
                product=product,
                new_quantity=serializer.validated_data['new_quantity'],
                created_by=request.user,
                reason=serializer.validated_data['reason'],
                note=serializer.validated_data.get('note', '')
            )
        except (StockError, StateConflictError, ValidationError) as error:
            return self.handle_service_error(error)

        return Response({
            'detail': 'Stock adjusted successfully.'
        })

    @action(detail=True, methods=['get'])
    def movements(self, request, pk=None):
        product = self.get_object()
        movements = product.stock_movements.all()

        serializer = StockMovementSerializer(
            movements,
            many=True
        )

        return Response(serializer.data)