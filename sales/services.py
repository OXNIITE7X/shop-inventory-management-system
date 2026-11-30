from django.db import transaction
from django.utils import timezone

from inventory.exceptions import StockError, StateConflictError
from inventory.models import StockMovement
from inventory.services import apply_stock_change, lock_product
from sales.models import Sale


def list_sales(status=None, search=None, date=None):
    sales = Sale.objects.select_related(
        'product',
        'created_by',
        'cancelled_by'
    )

    if status:
        sales = sales.filter(status=status)

    if search:
        sales = sales.filter(product__name__icontains=search)

    if date:
        sales = sales.filter(created_at__date=date)

    return sales

@transaction.atomic
def record_sale(product, quantity, created_by, note=""):
    product = lock_product(product)

    if not product.is_active:
        raise StockError(
            "This product is archived.",
            field="product"
        )

    if quantity <= 0:
        raise StockError(
            "Quantity must be greater than zero."
        )

    if quantity > product.quantity:
        raise StockError(
            f"Only {product.quantity} units are available."
        )

    sale = Sale.objects.create(
        product=product,
        quantity=quantity,
        unit_price=product.unit_price,
        created_by=created_by
    )

    apply_stock_change(
        product,
        -quantity,
        StockMovement.REASON_SALE,
        created_by,
        note=note,
        sale=sale
    )

    return sale


@transaction.atomic
def cancel_sale(sale, cancelled_by):
    sale = Sale.objects.select_for_update().get(pk=sale.pk)

    if sale.status == Sale.STATUS_CANCELLED:
        raise StateConflictError(
            "This sale has already been cancelled."
        )

    product = lock_product(sale.product)

    sale.status = Sale.STATUS_CANCELLED
    sale.cancelled_by = cancelled_by
    sale.cancelled_at = timezone.now()

    sale.save(update_fields=[
        'status',
        'cancelled_by',
        'cancelled_at'
    ])

    apply_stock_change(
        product,
        sale.quantity,
        StockMovement.REASON_SALE_CANCELLED,
        cancelled_by,
        sale=sale
    )

    return sale