from django.db import transaction
from django.core.exceptions import ValidationError
from inventory.models import Product, StockMovement
from sales.models import Sale
from django.utils import timezone

def record_sale(product, quantity, created_by, note=''):
    with transaction.atomic():
        product = Product.objects.select_for_update().get(pk=product.pk)

        if not product.is_active:
            raise ValidationError('Cannot sell an archived product')

        if quantity <= 0:
            raise ValidationError('Quantity must be greater than zero')

        if quantity > product.quantity:
            raise ValidationError('Not enough stock available')

        sale = Sale.objects.create(
            product=product,
            quantity=quantity,
            unit_price=product.unit_price,
            created_by=created_by
        )

        product.quantity -= quantity
        product.save(update_fields=['quantity', 'updated_at'])

        StockMovement.objects.create(
            product=product,
            change=-quantity,
            reason=StockMovement.REASON_SALE,
            created_by=created_by,
            note=note,
            sale=sale
        )

    return sale

def cancel_sale(sale, cancelled_by, note=''):
    with transaction.atomic():
        sale = Sale.objects.select_for_update().get(pk=sale.pk)

        if sale.status == Sale.STATUS_CANCELLED:
            raise ValidationError('This sale has already been cancelled')

        product = Product.objects.select_for_update().get(pk=sale.product_id)

        product.quantity += sale.quantity
        product.save(update_fields=['quantity', 'updated_at'])

        sale.status = Sale.STATUS_CANCELLED
        sale.cancelled_by = cancelled_by
        sale.cancelled_at = timezone.now()

        sale.save(update_fields=[
            'status',
            'cancelled_by',
            'cancelled_at'
        ])

        StockMovement.objects.create(
            product=product,
            change=sale.quantity,
            reason=StockMovement.REASON_SALE_CANCELLED,
            created_by=cancelled_by,
            note=note,
            sale=sale
        )
        
    return sale