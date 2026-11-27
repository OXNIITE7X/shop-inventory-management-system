from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.contrib.auth.decorators import login_required, user_passes_test
from sales.forms import SaleForm
from sales.models import Sale
from sales.services import record_sale, cancel_sale
from django.core.paginator import Paginator


# Check user roles
def is_manager(user):
    return user.is_superuser or user.groups.filter(name='Manager').exists()


def is_cashier(user):
    return user.groups.filter(name='Cashier').exists()


def is_staff_member(user):
    return is_manager(user) or is_cashier(user)


@login_required
@user_passes_test(is_staff_member)
def sale_create(request):
    form = SaleForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        try:
            record_sale(
                product=form.cleaned_data['product'],
                quantity=form.cleaned_data['quantity'],
                created_by=request.user,
                note=form.cleaned_data['note']
            )

            messages.success(request, 'Sale recorded successfully.')
            return redirect('sale_list')

        except ValidationError as error:
            form.add_error(None, error)

    return render(request, 'sales/sale_form.html', {
        'form': form
    })


@login_required
@user_passes_test(is_staff_member)
def sale_list(request):
    sales = Sale.objects.select_related(
        'product',
        'created_by'
    ).order_by('-created_at')

    if not is_manager(request.user):
        sales = sales.filter(created_by=request.user)

    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    date_filter = request.GET.get('date', '')

    if search_query:
        sales = sales.filter(
            product__name__icontains=search_query
        )

    if status_filter:
        sales = sales.filter(status=status_filter)

    if date_filter:
        sales = sales.filter(created_at__date=date_filter)

    paginator = Paginator(sales, 10)
    page_number = request.GET.get('page')
    sales = paginator.get_page(page_number)

    return render(request, 'sales/sale_list.html', {
        'sales': sales,
        'is_manager': is_manager(request.user),
        'search_query': search_query,
        'status_filter': status_filter,
        'date_filter': date_filter
    })

@login_required
@user_passes_test(is_manager)
def sale_cancel(request, pk):
    if request.method == 'POST':
        sale = get_object_or_404(Sale, pk=pk)

        try:
            cancel_sale(
                sale=sale,
                cancelled_by=request.user
            )

            messages.success(request, 'Sale cancelled successfully.')

        except ValidationError as error:
            messages.error(request, str(error))

    return redirect('sale_list')