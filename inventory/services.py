from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import F
from django.db.models.deletion import ProtectedError

from inventory.exceptions import StockError, StateConflictError
from inventory.models import Product, StockMovement
from sales.models import Sale

def name_is_taken(name, exclude_pk=None):
    return Product.objects.filter(name__iexact=name).exclude(pk=exclude_pk).exists()

def filter_products(search="", category=None, low_stock=False, include_archived=False):
    products = Product.objects.select_related("category")
    if not include_archived:
        products = products.filter(is_active=True)
    if search:
        products = products.filter(name__icontains=search)
    if category:
        products = products.filter(category=category)
    if low_stock:
        products = products.filter(quantity__lt=F("reorder_level"))
    return products

def lock_product(product):
    return Product.objects.select_for_update().get(pk=product.pk)

@transaction.atomic
def apply_stock_change(product, change, reason, user, note="", sale=None):
    new_quantity = product.quantity + change
    if new_quantity < 0:
        raise StockError("Insufficient stock.")
    if change == 0:
        raise StockError("Stock quantity has not changed.")
    product.quantity = new_quantity

    product.save(update_fields=["quantity", "updated_at"])
    StockMovement.objects.create(
        product=product,
        change=change,
        reason=reason,
        created_by=user,
        note=note,
        sale=sale
    )
    return product

def create_product(name, category, unit_price, reorder_level, quantity=0, created_by=None):
    name = name.strip()
    if not name:
        raise ValidationError("Product name cannot be empty.")
    if unit_price < 0 or reorder_level < 0 or quantity < 0:
        raise ValidationError("Invalid product values.")
    if quantity > 0 and not created_by:
        raise ValidationError(
            "A user is required to record opening stock."
        )
    try:
        with transaction.atomic():
            product = Product.objects.create(
                name=name,
                category=category,
                unit_price=unit_price,
                quantity=0,
                reorder_level=reorder_level
            )

            if quantity > 0:
                product = receive_stock(
                    product,
                    quantity,
                    created_by,
                    note="Opening stock"
                )

    except IntegrityError:
        raise ValidationError(
            "A product with this name already exists."
        )

    return product

@transaction.atomic
def update_product(product, name, category, unit_price, reorder_level):
    name = name.strip()
    if not name or unit_price < 0 or reorder_level < 0:
        raise ValidationError("Invalid product details.")
    
    product = lock_product(product)

    if not product.is_active:
        raise StateConflictError(
            "Cannot update an archived product."
        )

    product.name = name
    product.category = category
    product.unit_price = unit_price
    product.reorder_level = reorder_level

    try:
        with transaction.atomic():
            product.save()
    except IntegrityError:
        raise ValidationError(
        "A product with this name already exists."
        )

    return product

@transaction.atomic
def receive_stock(product, quantity, created_by, note=""):
    product = lock_product(product)

    if not product.is_active:
        raise StateConflictError(
            "Cannot receive stock for an archived product."
        )

    if quantity < 1:
        raise StockError("Quantity must be at least 1.")

    return apply_stock_change(
        product,
        quantity,
        StockMovement.REASON_RECEIVED,
        created_by,
        note=note
    )

@transaction.atomic
def adjust_stock(product, new_quantity, created_by, reason, note=""):
    product = lock_product(product)

    if not product.is_active:
        raise StateConflictError(
            "Cannot adjust stock for an archived product."
        )

    if not reason or not reason.strip():
        raise StockError("An adjustment reason is required.")

    if new_quantity < 0:
        raise StockError("Stock quantity cannot be negative.")

    change = new_quantity - product.quantity

    if change == 0:
        raise StockError("The new quantity is unchanged.")

    movement_note = reason.strip()

    if note:
        movement_note += f": {note.strip()}"

    return apply_stock_change(
        product,
        change,
        StockMovement.REASON_ADJUSTMENT,
        created_by,
        note=movement_note
    )

@transaction.atomic
def archive_product(product):
    product = lock_product(product)

    if not product.is_active:
        raise StateConflictError(
            "Product is already archived."
        )

    product.is_active = False
    product.save(update_fields=["is_active", "updated_at"])

    return product

@transaction.atomic
def restore_product(product):
    product = lock_product(product)

    if product.is_active:
        raise StateConflictError(
            "Product is already active."
        )

    product.is_active = True
    product.save(update_fields=["is_active", "updated_at"])

    return product

@transaction.atomic
def delete_product(product):
    product = lock_product(product)

    has_sales = Sale.objects.filter(product=product).exists()

    has_movements = StockMovement.objects.filter(
        product=product
    ).exists()

    if has_sales or has_movements:
        raise StateConflictError(
            "Cannot delete a product with sales or stock history. "
            "Archive it instead."
        )

    try:
        product.delete()

    except ProtectedError:
        raise StateConflictError(
            "This product is referenced by another record."
        )