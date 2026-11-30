from django import forms
from inventory.models import Product
from sales.models import Sale


class SaleForm(forms.Form):
    product = forms.ModelChoiceField(
        queryset=Product.objects.filter(is_active=True)
    )

    quantity = forms.IntegerField(min_value=1)

    note = forms.CharField(
        required=False,
        widget=forms.Textarea
    )


class SaleFilterForm(forms.Form):
    search = forms.CharField(
        required=False
    )

    status = forms.ChoiceField(
        choices=[('', 'All statuses')] + Sale.STATUS_CHOICES,
        required=False
    )

    date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'})
    )