from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.views.generic import DetailView, FormView, ListView

from accounts.mixins import ManagerRequiredMixin, StaffRequiredMixin
from inventory.exceptions import StateConflictError, StockError
from sales.forms import SaleFilterForm, SaleForm
from sales.models import Sale
from sales.services import cancel_sale, list_sales, record_sale


class SaleCreateView(StaffRequiredMixin, FormView):
    form_class = SaleForm
    template_name = "sales/sale_form.html"

    def form_valid(self, form):
        try:
            sale = record_sale(
                product=form.cleaned_data["product"],
                quantity=form.cleaned_data["quantity"],
                created_by=self.request.user,
                note=form.cleaned_data["note"]
            )
        except StockError as error:
            form.add_error(error.field, str(error))
            return self.form_invalid(form)

        messages.success(self.request, f"Sale {sale.number} recorded.")
        return redirect(sale)


class SaleListView(StaffRequiredMixin, ListView):
    template_name = "sales/sale_list.html"
    context_object_name = "sales"
    paginate_by = 20

    def get_queryset(self):
        self.filter_form = SaleFilterForm(self.request.GET or None)

        if self.filter_form.is_valid():
            filters = self.filter_form.cleaned_data
        else:
            filters = {}

        return list_sales(
            status=filters.get("status"),
            search=filters.get("search"),
            date=filters.get("date")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["filter_form"] = self.filter_form
        context["search_query"] = self.request.GET.get("search", "")
        context["status_filter"] = self.request.GET.get("status", "")
        context["date_filter"] = self.request.GET.get("date", "")

        return context

class SaleDetailView(StaffRequiredMixin, DetailView):
    template_name = "sales/sale_detail.html"

    def get_queryset(self):
        return list_sales()


class SaleCancelView(ManagerRequiredMixin, View):
    http_method_names = ["post"]

    def post(self, request, pk):
        sale = get_object_or_404(Sale, pk=pk)

        try:
            cancel_sale(sale, request.user)

        except StateConflictError as error:
            messages.error(request, str(error))

        else:
            messages.success(
                request,
                f"Sale {sale.number} cancelled and stock restored."
            )

        return redirect(sale)