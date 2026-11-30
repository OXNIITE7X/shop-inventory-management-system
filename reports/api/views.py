from rest_framework.views import APIView
from rest_framework.response import Response

from accounts.permissions import IsManager
from reports.queries import (
    get_stock_value,
    get_low_stock_products,
    sales_summary
)

from .serializers import ReportSummarySerializer


class ReportSummaryAPIView(APIView):
    permission_classes = [IsManager]

    def get(self, request):
        data = {
            'stock_value': get_stock_value(),
            'low_stock_products': get_low_stock_products(),
            'sales': sales_summary(),
        }

        serializer = ReportSummarySerializer(data)
        return Response(serializer.data)