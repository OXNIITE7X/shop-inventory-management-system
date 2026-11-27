from django.db.models import Sum, F, DecimalField, ExpressionWrapper
from inventory.models import Product
from sales.models import Sale
from django.db.models import Count
from django.utils import timezone


def get_stock_value():
    return Product.objects.filter(
        is_active=True
    ).aggregate(
        total=Sum(
            F('quantity') * F('unit_price'),
            output_field=DecimalField()
        )
    )['total'] or 0

def get_low_stock_products():
    return Product.objects.filter(
        is_active=True,
        quantity__lte=F('reorder_level')
    )

def sales_summary():
    today = timezone.localdate()

    today_sales = Sale.objects.filter(
        status=Sale.STATUS_COMPLETED,
        created_at__date=today
    )

    today_revenue = today_sales.aggregate(
        total=Sum(
            F('quantity') * F('unit_price'),
            output_field=DecimalField()
        )
    )['total'] or 0
    
    today_sales_count = today_sales.count()

    all_completed_sales = Sale.objects.filter(
        status=Sale.STATUS_COMPLETED
    )

    total_revenue = all_completed_sales.aggregate(
        total=Sum(
            F('quantity') * F('unit_price'),
            output_field=DecimalField()
        )
    )['total'] or 0

    total_sales_count = all_completed_sales.count()

    cancelled_sales_count = Sale.objects.filter(
        status=Sale.STATUS_CANCELLED
    ).count()

    return {
    'today_sales_count': today_sales_count,
    'today_revenue': today_revenue,
    'total_sales_count': total_sales_count,
    'total_revenue': total_revenue,
    'cancelled_sales_count': cancelled_sales_count
}