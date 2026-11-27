from django.shortcuts import render
from reports.queries import (get_stock_value, get_low_stock_products, sales_summary)
from django.contrib.auth.decorators import login_required, user_passes_test

# Create your views here.

def is_manager(user):
    return user.is_superuser or user.groups.filter(name='Manager').exists()

@login_required
@user_passes_test(is_manager)
def reports_dashboard(request):
    context = {
        'stock_value': get_stock_value(),
        'low_stock_products': get_low_stock_products(),
        'sales': sales_summary(),
    }

    return render(request, 'reports/dashboard.html', context)