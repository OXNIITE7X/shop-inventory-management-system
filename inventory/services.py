from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from inventory.models import Product, StockMovement
from sales.models import Sale


def create_product(name, category, unit_price, reorder_level):
    name = name.strip()

    if not name:
        raise ValidationError('Product name cannot be empty.')

    if unit_price <= 0:
        raise ValidationError('Price must be greater than zero.')

    if reorder_level < 0:
        raise ValidationError('Reorder level cannot be negative.')

    try:
        with transaction.atomic():
            product = Product.objects.create(
                name=name,
                category=category,
                unit_price=unit_price,
                reorder_level=reorder_level
            )
    except IntegrityError:
        raise ValidationError(
            'A product with this name already exists.'
        )

    return product


def update_product(product, name, category, unit_price, reorder_level):
    name = name.strip()

    if not product.is_active:
        raise ValidationError(
            'Cannot update an archived product.'
        )

    if not name:
        raise ValidationError('Product name cannot be empty.')

    if unit_price <= 0:
        raise ValidationError('Price must be greater than zero.')

    if reorder_level < 0:
        raise ValidationError('Reorder level cannot be negative.')

    try:
        with transaction.atomic():
            product = Product.objects.select_for_update().get(
                pk=product.pk
            )

            if not product.is_active:
                raise ValidationError(
                    'Cannot update an archived product.'
                )

            product.name = name
            product.category = category
            product.unit_price = unit_price
            product.reorder_level = reorder_level

            product.save()

    except IntegrityError:
        raise ValidationError(
            'A product with this name already exists.'
        )

    return product


def receive_stock(product, quantity, created_by, note=''):
    if quantity <= 0:
        raise ValidationError(
            'Quantity must be greater than zero.'
        )

    with transaction.atomic():
        product = Product.objects.select_for_update().get(
            pk=product.pk
        )

        if not product.is_active:
            raise ValidationError(
                'Cannot receive stock for an archived product.'
            )

        product.quantity += quantity
        product.save(update_fields=['quantity', 'updated_at'])

        StockMovement.objects.create(
            product=product,
            change=quantity,
            reason=StockMovement.REASON_RECEIVED,
            created_by=created_by,
            note=note
        )

    return product


def adjust_stock(product, new_quantity, created_by, note=''):
    if new_quantity < 0:
        raise ValidationError(
            'Stock quantity cannot be negative.'
        )

    with transaction.atomic():
        product = Product.objects.select_for_update().get(
            pk=product.pk
        )

        if not product.is_active:
            raise ValidationError(
                'Cannot adjust stock for an archived product.'
            )

        change = new_quantity - product.quantity

        if change == 0:
            raise ValidationError(
                'There is no stock difference to adjust.'
            )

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
        product = Product.objects.select_for_update().get(
            pk=product.pk
        )

        if not product.is_active:
            raise ValidationError(
                'Product is already archived.'
            )

        product.is_active = False
        product.save(update_fields=['is_active', 'updated_at'])

    return product


def restore_product(product):
    with transaction.atomic():
        product = Product.objects.select_for_update().get(
            pk=product.pk
        )

        if product.is_active:
            raise ValidationError(
                'Product is already active.'
            )

        product.is_active = True
        product.save(update_fields=['is_active', 'updated_at'])

    return product


def delete_product(product):
    with transaction.atomic():
        product = Product.objects.select_for_update().get(
            pk=product.pk
        )

        has_movements = StockMovement.objects.filter(
            product=product
        ).exists()

        has_sales = Sale.objects.filter(
            product=product
        ).exists()

        if has_movements or has_sales:
            raise ValidationError(
                'Cannot delete a product with stock movement or sales history.'
            )

        try:
            product.delete()
        except ProtectedError:
            raise ValidationError(
                'Cannot delete this product because it is referenced by other records.'
            )