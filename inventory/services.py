from inventory.models import Product, StockMovement
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.db import transaction


def create_product(name, category, unit_price, reorder_level):

    if not name.strip():
        raise ValidationError('product name cannot be empty')
    
    if unit_price <= 0:
        raise ValidationError('price must be greater than zero')
    
    if reorder_level < 0:
        raise ValidationError('reorder cannot be negative')
    
    try:
        product = Product.objects.create(
            name=name,
            category=category,
            unit_price=unit_price,
            reorder_level=reorder_level
        )
    except IntegrityError:
        raise ValidationError('A product with this name already exist')
    return product

def receive_stock(product, quantity, created_by, note=''):
    with transaction.atomic():
        product = Product.objects.select_for_update().get(pk=product.pk)

        if not product.is_active:
            raise ValidationError('Cannot receive stock for an archived product')
        
        if quantity <= 0:
            raise ValidationError('Quantity must be greater than zero')
        
        product.quantity += quantity
        product.save(update_fields=['quantity', 'updated_at'])

        StockMovement.objects.create(
            product=product,
            change=quantity,
            reason=StockMovement.REASON_RECIEVED,
            created_by=created_by,
            note=note
            )

    return product

def adjust_stock(product, new_quantity, created_by, note=''):
    with transaction.atomic():
        product = Product.objects.select_for_update().get(pk=product.pk)

        if not product.is_active:
            raise ValidationError('Cannot adjust stock for an archived product')

        if new_quantity < 0:
            raise ValidationError('Stock quantity cannot be negative')

        change = new_quantity - product.quantity

        if change == 0:
            raise ValidationError('There is no stock difference to adjust')

        product.quantity = new_quantity
        product.save(update_fields=['quantity', 'updated_at'])

        StockMovement.objects.create(
            product=product,
            change=change,
            reason=StockMovement.REASON_ADJUSTMENT,
            created_by=created_by,
            note=note
        )

    return product

def archive_product(product):
    with transaction.atomic():
        product = Product.objects.select_for_update().get(pk=product.pk)

        if not product.is_active:
            raise ValidationError('Product is already archived')

        product.is_active = False
        product.save(update_fields=['is_active', 'updated_at'])

    return product

def update_product(product, name, category, unit_price, reorder_level):

    if not product.is_active:
        raise ValidationError('Cannot adjust stock for an archived product')
    
    if not name.strip():
        raise ValidationError('Name cannot be empty')
    
    if unit_price <= 0:
        raise ValidationError('price must be greater than zero')
    
    if reorder_level < 0:
        raise ValidationError('reorder cannot be negative')
    
    try:
        with transaction.atomic():
            product.name=name
            product.category=category
            product.unit_price=unit_price
            product.reorder_level=reorder_level

        product.save()
    except IntegrityError:
            raise ValidationError('A product with this name already exist')