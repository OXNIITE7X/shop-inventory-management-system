from django.db import models
from django.conf import settings
from django.db.models.functions import Lower


# Create your models here.

class Category(models.Model):
    name = models.CharField(max_length=255, unique=True)

    class Meta:
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'


    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length=255)
    category  = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products')
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=0)
    reorder_level = models.PositiveIntegerField(default=5)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                Lower('name'),
                name='unique_product_name_ci'
            )
        ]

    def __str__(self):
        return self.name
    
class StockMovement(models.Model):
    REASON_RECEIVED = 'RECEIVED'
    REASON_SALE = 'SALE'
    REASON_SALE_CANCELLED = 'SALE_CANCELLED'
    REASON_ADJUSTMENT = 'ADJUSTMENT'

    REASON_CHOICES = [
        (REASON_RECEIVED, 'Received'),
        (REASON_SALE, 'Sale'),
        (REASON_SALE_CANCELLED, 'Sale Cancelled'),
        (REASON_ADJUSTMENT, 'Adjustment')
    ]

    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='stock_movements')
    change = models.IntegerField()
    reason = models.CharField(max_length=20, choices=REASON_CHOICES,)
    note = models.TextField(blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='stock_movements_created')
    created_at = models.DateTimeField(auto_now_add=True)
    sale = models.ForeignKey('sales.Sale', on_delete=models.PROTECT, null=True, blank=True, related_name='stock_movements')

    def __str__(self):
        return f'{self.product.name} - {self.reason} ({self.change})'