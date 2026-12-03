from datetime import timedelta
from decimal import Decimal

from django.db.models import Sum, F, DecimalField, Count
from django.utils import timezone

from inventory.models import Product
from sales.models import Sale


REPORT_DAYS = 7
MONEY = DecimalField(max_digits=14, decimal_places=2)
CENT = Decimal('0.01')


def as_money(amount):
    return (amount or Decimal('0')).quantize(CENT)


def get_stock_value():
    totals = Product.objects.filter(
        is_active=True
    ).aggregate(
        value=Sum(
            F('unit_price') * F('quantity'),
            output_field=MONEY
        )
    )

    return as_money(totals['value'])


def get_low_stock_products():
    return Product.objects.filter(
        is_active=True,
        quantity__lte=F('reorder_level')
    )


def completed_sales_since(since):
    return Sale.objects.filter(
        status=Sale.STATUS_COMPLETED,
        created_at__gte=since
    )


def sales_totals(since):
    return completed_sales_since(since).aggregate(
        count=Count('id'),
        revenue=Sum(
            F('unit_price') * F('quantity'),
            output_field=MONEY
        )
    )


def best_seller(since):
    return (
        completed_sales_since(since)
        .values('product_id', 'product__name')
        .annotate(
            quantity_sold=Sum('quantity')
        )
        .order_by('-quantity_sold', 'product__name')
        .first()
    )


def sales_summary():
    now = timezone.now()
    today = timezone.localdate()
    since = now - timedelta(days=REPORT_DAYS)

    today_sales = Sale.objects.filter(
        status=Sale.STATUS_COMPLETED,
        created_at__date=today
    )

    today_totals = today_sales.aggregate(
        count=Count('id'),
        revenue=Sum(
            F('unit_price') * F('quantity'),
            output_field=MONEY
        )
    )

    all_completed_sales = Sale.objects.filter(
        status=Sale.STATUS_COMPLETED
    )

    total_totals = all_completed_sales.aggregate(
        count=Count('id'),
        revenue=Sum(
            F('unit_price') * F('quantity'),
            output_field=MONEY
        )
    )

    weekly_totals = sales_totals(since)
    top = best_seller(since)

    cancelled_sales_count = Sale.objects.filter(
        status=Sale.STATUS_CANCELLED
    ).count()

    return {
        'today_sales_count': today_totals['count'],
        'today_revenue': as_money(today_totals['revenue']),
        'total_sales_count': total_totals['count'],
        'total_revenue': as_money(total_totals['revenue']),
        'cancelled_sales_count': cancelled_sales_count,
        'weekly_sales_count': weekly_totals['count'],
        'weekly_revenue': as_money(weekly_totals['revenue']),
        'best_seller': {
            'name': top['product__name'],
            'quantity_sold': top['quantity_sold']
        } if top else None,
    }