import pytest
from decimal import Decimal

from sales.models import Sale
from inventory.models import StockMovement
from inventory.exceptions import StockError, StateConflictError
from inventory.services import receive_stock, adjust_stock
from sales.services import record_sale, cancel_sale


@pytest.mark.django_db
def test_overselling_does_not_change_stock_or_create_records(product, cashier):
    initial_quantity = product.quantity
    initial_sales = Sale.objects.count()
    initial_movements = StockMovement.objects.count()

    with pytest.raises(StockError):
        record_sale(
            product=product,
            quantity=initial_quantity + 1,
            created_by=cashier
        )

    product.refresh_from_db()

    assert product.quantity == initial_quantity
    assert Sale.objects.count() == initial_sales
    assert StockMovement.objects.count() == initial_movements


@pytest.mark.django_db
def test_cancelling_sale_restores_stock(product, cashier, manager):
    initial_quantity = product.quantity

    sale = record_sale(
        product=product,
        quantity=3,
        created_by=cashier
    )

    product.refresh_from_db()
    assert product.quantity == initial_quantity - 3

    cancel_sale(
        sale=sale,
        cancelled_by=manager
    )

    product.refresh_from_db()
    sale.refresh_from_db()

    assert product.quantity == initial_quantity
    assert sale.status == Sale.STATUS_CANCELLED
    assert sale.cancelled_by == manager
    assert sale.cancelled_at is not None


@pytest.mark.django_db
def test_sale_cannot_be_cancelled_twice(product, cashier, manager):
    sale = record_sale(
        product=product,
        quantity=2,
        created_by=cashier
    )

    cancel_sale(
        sale=sale,
        cancelled_by=manager
    )

    product.refresh_from_db()
    quantity_after_first_cancel = product.quantity

    with pytest.raises(StateConflictError):
        cancel_sale(
            sale=sale,
            cancelled_by=manager
        )

    product.refresh_from_db()

    assert product.quantity == quantity_after_first_cancel
    assert StockMovement.objects.filter(
        sale=sale,
        reason=StockMovement.REASON_SALE_CANCELLED
    ).count() == 1


@pytest.mark.django_db
def test_sale_keeps_original_price_when_product_price_changes(
    product, cashier
):
    sale = record_sale(
        product=product,
        quantity=2,
        created_by=cashier
    )

    original_price = sale.unit_price
    original_total = sale.total

    product.unit_price = Decimal('2500.00')
    product.save()

    sale.refresh_from_db()

    assert sale.unit_price == original_price
    assert sale.total == original_total
    assert sale.total == original_price * 2


@pytest.mark.django_db
def test_stock_movements_match_product_quantity_after_operations(
    product, cashier, manager
):
    initial_quantity = product.quantity

    receive_stock(
        product=product,
        quantity=5,
        created_by=manager
    )

    sale = record_sale(
        product=product,
        quantity=3,
        created_by=cashier
    )

    adjust_stock(
        product=product,
        new_quantity=14,
        created_by=manager,
        reason='Physical stock count'
    )

    cancel_sale(
        sale=sale,
        cancelled_by=manager
    )

    product.refresh_from_db()

    total_movement_change = sum(
        movement.change
        for movement in StockMovement.objects.filter(product=product)
    )

    assert total_movement_change == product.quantity - initial_quantity
    assert product.quantity == 17