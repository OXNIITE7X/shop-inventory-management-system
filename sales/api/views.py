from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from django.core.exceptions import ValidationError

from accounts.permissions import IsStaffMember, IsManager
from inventory.exceptions import StockError, StateConflictError
from sales.models import Sale
from sales.services import list_sales, cancel_sale

from .serializers import SaleSerializer
from rest_framework import mixins

class SaleViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet
):

    serializer_class = SaleSerializer
    permission_classes = [IsStaffMember]

    def get_queryset(self):
        return list_sales(
            status=self.request.query_params.get('status'),
            search=self.request.query_params.get('search'),
            date=self.request.query_params.get('date')
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            sale = serializer.save()
        except StockError as error:
            return Response(
                {'detail': str(error)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except ValidationError as error:
            return Response(
                {'detail': error.messages},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            self.get_serializer(sale).data,
            status=status.HTTP_201_CREATED
        )

    @action(
        detail=True,
        methods=['post'],
        permission_classes=[IsManager]
    )
    def cancel(self, request, pk=None):
        sale = self.get_object()

        try:
            sale = cancel_sale(
                sale=sale,
                cancelled_by=request.user
            )
        except StateConflictError as error:
            return Response(
                {'detail': str(error)},
                status=status.HTTP_409_CONFLICT
            )
        except (StockError, ValidationError) as error:
            return Response(
                {'detail': str(error)},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            self.get_serializer(sale).data,
            status=status.HTTP_200_OK
        )