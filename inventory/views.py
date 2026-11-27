from django.shortcuts import render, redirect
from inventory.models import Product, Category
from inventory.forms import ProductForm
from django.core.exceptions import ValidationError
from inventory.services import create_product, update_product, archive_product
from django.contrib.auth.decorators import login_required
from django.contrib.auth.decorators import user_passes_test
from django.core.paginator import Paginator

# Create your views here.

def is_manager(user):
    return user.is_superuser or user.groups.filter(name='Manager').exists()

@login_required
def product_list(request):
    products = Product.objects.filter(is_active=True)
    categories = Category.objects.all()

    search_query = request.GET.get('search', '')
    category_id = request.GET.get('category', '')
    stock_status = request.GET.get('stock_status', '')

    if search_query:
        products = products.filter(name__icontains=search_query)

    if category_id:
        products = products.filter(category_id=category_id)

    if stock_status == 'low':
        products = products.filter(quantity__lte=F('reorder_level'))

    elif stock_status == 'in':
        products = products.filter(quantity__gt=F('reorder_level'))

    paginator = Paginator(products, 10)
    page_number = request.GET.get('page')
    products = paginator.get_page(page_number)

    return render(request, 'inventory/product_list.html', {
        'products': products,
        'categories': categories,
        'is_manager': is_manager(request.user),
        'search_query': search_query,
        'selected_category': category_id,
        'stock_status': stock_status
    })

@login_required
@user_passes_test(is_manager)
def product_create(request):
    form = ProductForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        try:
            create_product(
                name=form.cleaned_data['name'],
                category=form.cleaned_data['category'],
                unit_price=form.cleaned_data['unit_price'],
                reorder_level=form.cleaned_data['reorder_level']
            )
            return redirect('product_list')

        except ValidationError as error:
            form.add_error(None, error)

    return render(request, 'inventory/product_form.html', {'form': form})

@login_required
@user_passes_test(is_manager)
def product_update(request, pk):
    product = Product.objects.get(pk=pk)

    form = ProductForm(request.POST or None, instance=product)

    if request.method == 'POST' and form.is_valid():
        try:
            update_product(
                product=product,
                name=form.cleaned_data['name'],
                category=form.cleaned_data['category'],
                unit_price=form.cleaned_data['unit_price'],
                reorder_level=form.cleaned_data['reorder_level']
            )

            return redirect('product_list')

        except ValidationError as error:
            form.add_error(None, error)

    return render(request, 'inventory/product_form.html', {
        'form': form,
        'title': 'Update Product'
    })

@login_required
@user_passes_test(is_manager)
def product_archive(request, pk):
    if request.method == 'POST':
        product = Product.objects.get(pk=pk)

        try:
            archive_product(product)
            return redirect('product_list')

        except ValidationError as error:
            return render(request, 'inventory/product_list.html', {
                'products': Product.objects.filter(is_active=True),
                'is_manager': is_manager(request.user),
                'error': error
            })

    return redirect('product_list')