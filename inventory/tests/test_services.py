from decimal import Decimal

from django.db.models import Sum

from inventory.models import Product, StockMovement
from inventory.services import (
    create_product,
    update_product,
    archive_product,
    restore_product,
    receive_stock,
    adjust_stock,
)
from sales.services import record_sale, cancel_sale

def test_receive_stock_increases_quantity(product, manager):
    receive_stock(
        product=product,
        quantity=5,
        created_by=manager
    )

    product.refresh_from_db()

    assert product.quantity == 15

    movement = StockMovement.objects.get(product=product)

    assert movement.change == 5
    assert movement.reason == StockMovement.REASON_RECEIVED
    assert movement.created_by == manager

def test_adjust_stock_updates_quantity(product, manager):
    adjust_stock(
        product=product,
        new_quantity=15,
        created_by=manager,
        reason="Physical stock count"
    )

    product.refresh_from_db()

    assert product.quantity == 15

    movement = StockMovement.objects.get(product=product)

    assert movement.change == 5
    assert movement.reason == StockMovement.REASON_ADJUSTMENT
    assert movement.created_by == manager

def test_archive_product(product):
    archive_product(product)

    product.refresh_from_db()

    assert product.is_active is False

def test_restore_product(product):
    archive_product(product)

    restore_product(product)

    product.refresh_from_db()

    assert product.is_active is True

def test_stock_movements_match_product_quantity(product, manager):
    receive_stock(product, 5, manager)

    sale = record_sale(
        product=product,
        quantity=3,
        created_by=manager
    )

    adjust_stock(
        product=product,
        new_quantity=14,
        created_by=manager,
        reason="Physical stock count"
    )

    cancel_sale(sale, manager)

    product.refresh_from_db()

    total_movements = StockMovement.objects.filter(
        product=product
    ).aggregate(total=Sum('change'))['total'] or 0

    assert product.quantity == 17
    assert product.quantity == 10 + total_movements