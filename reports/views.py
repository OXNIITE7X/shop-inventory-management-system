from django.shortcuts import render
from django.views import View

from accounts.mixins import ManagerRequiredMixin
from reports.queries import (
    get_stock_value,
    get_low_stock_products,
    sales_summary
)


class ReportsDashboardView(ManagerRequiredMixin, View):

    def get(self, request):
        context = {
            'stock_value': get_stock_value(),
            'low_stock_products': get_low_stock_products(),
            'sales': sales_summary(),
        }

        return render(request, 'reports/dashboard.html', context)