import pytest
from decimal import Decimal
from datetime import timedelta
from django.utils import timezone

from sales.models import Sale
from reports.queries import (
    get_stock_value,
    get_low_stock_products,
    sales_summary,
)


@pytest.mark.django_db
def test_get_stock_value(product):
    expected = product.quantity * product.unit_price

    assert get_stock_value() == expected


@pytest.mark.django_db
def test_get_stock_value_excludes_archived_products(product):
    product.is_active = False
    product.save()

    assert get_stock_value() == Decimal('0.00')


@pytest.mark.django_db
def test_get_low_stock_products(product):
    product.quantity = 3
    product.save()

    assert product in get_low_stock_products()


@pytest.mark.django_db
def test_get_low_stock_products_excludes_archived_products(product):
    product.quantity = 2
    product.is_active = False
    product.save()

    assert product not in get_low_stock_products()


@pytest.mark.django_db
def test_sales_summary_calculates_sales_correctly(product, cashier):
    today = timezone.now()

    Sale.objects.create(
        product=product,
        quantity=2,
        unit_price=Decimal('1000.00'),
        created_by=cashier,
    )

    old_sale = Sale.objects.create(
        product=product,
        quantity=3,
        unit_price=Decimal('1000.00'),
        created_by=cashier,
    )

    Sale.objects.filter(pk=old_sale.pk).update(
        created_at=today - timedelta(days=2)
    )

    Sale.objects.create(
        product=product,
        quantity=1,
        unit_price=Decimal('1000.00'),
        created_by=cashier,
        status=Sale.STATUS_CANCELLED,
    )

    summary = sales_summary()

    assert summary['today_sales_count'] == 1
    assert summary['today_revenue'] == Decimal('2000.00')
    assert summary['total_sales_count'] == 2
    assert summary['total_revenue'] == Decimal('5000.00')
    assert summary['cancelled_sales_count'] == 1