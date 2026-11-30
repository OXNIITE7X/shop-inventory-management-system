from django import forms
from inventory.models import Product


class ProductForm(forms.ModelForm):

    class Meta:
        model = Product
        fields = [
            'name',
            'category',
            'unit_price',
            'reorder_level'
        ]

from django import forms
from inventory.models import Product


class ProductForm(forms.ModelForm):

    class Meta:
        model = Product
        fields = [
            'name',
            'category',
            'unit_price',
            'reorder_level'
        ]


class ReceiveStockForm(forms.Form):
    quantity = forms.IntegerField(min_value=1)
    note = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 3})
    )

class AdjustStockForm(forms.Form):
    new_quantity = forms.IntegerField(min_value=0)

    reason = forms.CharField(
        max_length=255,
        label='Reason for Adjustment'
    )

    note = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 3})
    )