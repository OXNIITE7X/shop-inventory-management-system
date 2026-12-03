from django.shortcuts import get_object_or_404, redirect
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import F
from django.contrib import messages
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, FormView, UpdateView, DetailView
from inventory.exceptions import StateConflictError

from inventory.models import Product, Category
from inventory.forms import (
    ProductForm,
    ReceiveStockForm,
    AdjustStockForm
)
from inventory.services import (
    create_product,
    update_product,
    archive_product,
    receive_stock,
    adjust_stock,
    restore_product,
    delete_product
)

from accounts.mixins import (
    StaffRequiredMixin,
    ManagerRequiredMixin,
)


# PRODUCT LIST

class ProductListView(StaffRequiredMixin, ListView):
    model = Product
    template_name = 'inventory/product_list.html'
    context_object_name = 'products'
    paginate_by = 10

    def get_queryset(self):
        product_status = self.request.GET.get(
            'product_status', 'active'
        )

        if product_status == 'archived':
            products = Product.objects.filter(is_active=False)
        else:
            products = Product.objects.filter(is_active=True)

        search_query = self.request.GET.get('search', '')
        category_id = self.request.GET.get('category', '')
        stock_status = self.request.GET.get('stock_status', '')

        if search_query:
            products = products.filter(name__icontains=search_query)

        if category_id:
            products = products.filter(category_id=category_id)

        if stock_status == 'low':
            products = products.filter(
                quantity__lte=F('reorder_level')
            )

        elif stock_status == 'in':
            products = products.filter(
                quantity__gt=F('reorder_level')
            )

        return products.order_by('name')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['categories'] = Category.objects.all()
        context['search_query'] = self.request.GET.get('search', '')
        context['selected_category'] = self.request.GET.get(
            'category', ''
        )
        context['stock_status'] = self.request.GET.get(
            'stock_status', ''
        )
        context['product_status'] = self.request.GET.get(
            'product_status', 'active'
        )

        return context


# CREATE PRODUCT

class ProductCreateView(ManagerRequiredMixin, FormView):
    template_name = 'inventory/product_form.html'
    form_class = ProductForm
    success_url = reverse_lazy('inventory:product_list')

    def form_valid(self, form):
        try:
            create_product(
                name=form.cleaned_data['name'],
                category=form.cleaned_data['category'],
                unit_price=form.cleaned_data['unit_price'],
                reorder_level=form.cleaned_data['reorder_level']
            )

            messages.success(
                self.request,
                'Product created successfully.'
            )

            return super().form_valid(form)

        except ValidationError as error:
            form.add_error(None, error)
            return self.form_invalid(form)


# UPDATE PRODUCT

class ProductUpdateView(ManagerRequiredMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'inventory/product_form.html'
    success_url = reverse_lazy('inventory:product_list')

    def form_valid(self, form):
        try:
            update_product(
                product=self.object,
                name=form.cleaned_data['name'],
                category=form.cleaned_data['category'],
                unit_price=form.cleaned_data['unit_price'],
                reorder_level=form.cleaned_data['reorder_level']
            )

            messages.success(
                self.request,
                'Product updated successfully.'
            )

            return redirect(self.get_success_url())

        except ValidationError as error:
            form.add_error(None, error)
            return self.form_invalid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Update Product'
        return context


# ARCHIVE PRODUCT

class ProductArchiveView(ManagerRequiredMixin, View):

    def post(self, request, pk):
        product = get_object_or_404(Product, pk=pk)

        try:
            archive_product(product)

            messages.success(
                request,
                'Product archived successfully.'
            )

        except ValidationError as error:
            messages.error(request, str(error))

        return redirect('inventory:product_list')


# RECEIVE STOCK

class ReceiveStockView(ManagerRequiredMixin, FormView):
    template_name = 'inventory/stock_form.html'
    form_class = ReceiveStockForm
    success_url = reverse_lazy('inventory:product_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['product'] = get_object_or_404(
            Product,
            pk=self.kwargs['pk']
        )

        context['title'] = 'Receive Stock'

        return context

    def form_valid(self, form):
        product = get_object_or_404(
            Product,
            pk=self.kwargs['pk']
        )

        try:
            receive_stock(
                product=product,
                quantity=form.cleaned_data['quantity'],
                created_by=self.request.user,
                note=form.cleaned_data['note']
            )

            messages.success(
                self.request,
                'Stock received successfully.'
            )

            return super().form_valid(form)

        except ValidationError as error:
            form.add_error(None, error)
            return self.form_invalid(form)


# ADJUST STOCK

class AdjustStockView(ManagerRequiredMixin, FormView):
    template_name = 'inventory/stock_form.html'
    form_class = AdjustStockForm
    success_url = reverse_lazy('inventory:product_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['product'] = get_object_or_404(
            Product,
            pk=self.kwargs['pk']
        )

        context['title'] = 'Adjust Stock'

        return context

    def form_valid(self, form):
        product = get_object_or_404(
            Product,
            pk=self.kwargs['pk']
        )

        try:
            adjust_stock(
                product=product,
                new_quantity=form.cleaned_data['new_quantity'],
                created_by=self.request.user,
                reason=form.cleaned_data['reason'],
                note=form.cleaned_data['note']
            )

            messages.success(
                self.request,
                'Stock adjusted successfully.'
            )

            return super().form_valid(form)

        except ValidationError as error:
            form.add_error(None, error)
            return self.form_invalid(form)

# RESTORE PRODUCT
class ProductRestoreView(ManagerRequiredMixin, View):
    def post(self, request, pk):
        product = get_object_or_404(Product, pk=pk)

        try:
            restore_product(product)
            messages.success(request, 'Product restored successfully.')
        except ValidationError as error:
            messages.error(request, str(error))

        return redirect('inventory:product_list')


# DELETE PRODUCT
class ProductDeleteView(ManagerRequiredMixin, View):
    def post(self, request, pk):
        product = get_object_or_404(Product, pk=pk)

        try:
            delete_product(product)
            messages.success(request, 'Product deleted successfully.')
        except (ValidationError, StateConflictError) as error:
            messages.error(request, str(error))

        return redirect('inventory:product_list')

# PRODUCT DETAIL
class ProductDetailView(StaffRequiredMixin, DetailView):
    model = Product
    template_name = 'inventory/product_detail.html'
    context_object_name = 'product'