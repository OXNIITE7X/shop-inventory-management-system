from django import forms
from inventory.models import Product


class SaleForm(forms.Form):
    product = forms.ModelChoiceField(
        queryset=Product.objects.filter(is_active=True)
    )

    quantity = forms.IntegerField(min_value=1)

    note = forms.CharField(
        required=False,
        widget=forms.Textarea
    )