from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.utils import timezone
from django.db.models import Sum, F, ExpressionWrapper, DecimalField
from django.views.generic import TemplateView
from inventory.models import Product, Category
from sales.models import Sale
from accounts.roles import is_manager, is_cashier
from accounts.mixins import StaffRequiredMixin, ManagerRequiredMixin


@login_required
def home(request):
    if is_manager(request.user):
        return redirect('manager_dashboard')

    if is_cashier(request.user):
        return redirect('cashier_dashboard')

    raise PermissionDenied


class ManagerDashboardView(ManagerRequiredMixin, TemplateView):
    template_name = 'accounts/manager_dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        total_products = Product.objects.filter(
            is_active=True
        ).count()

        total_categories = Category.objects.count()

        total_stock = Product.objects.filter(
            is_active=True
        ).aggregate(total=Sum('quantity'))['total'] or 0

        total_sales = Sale.objects.filter(
            status=Sale.STATUS_COMPLETED
        ).count()

        low_stock_products = Product.objects.filter(
            is_active=True,
            quantity__lte=F('reorder_level')
        )

        recent_sales = Sale.objects.filter(
            status=Sale.STATUS_COMPLETED
        ).select_related(
            'product', 'created_by'
        ).order_by('-created_at')[:5]

        context.update({
            'total_products': total_products,
            'total_categories': total_categories,
            'total_stock': total_stock,
            'total_sales': total_sales,
            'low_stock_products': low_stock_products,
            'recent_sales': recent_sales,
        })

        return context


class CashierDashboardView(StaffRequiredMixin, TemplateView):
    template_name = 'accounts/cashier_dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        today = timezone.localdate()

        todays_sales = Sale.objects.filter(
            created_by=self.request.user,
            status=Sale.STATUS_COMPLETED,
            created_at__date=today
        )

        total_sales = todays_sales.count()

        total_revenue = todays_sales.aggregate(
            total=Sum(
                ExpressionWrapper(
                    F('quantity') * F('unit_price'),
                    output_field=DecimalField(
                        max_digits=12,
                        decimal_places=2
                    )
                )
            )
        )['total'] or 0

        recent_sales = todays_sales.annotate(
            total_amount=ExpressionWrapper(
                F('quantity') * F('unit_price'),
                output_field=DecimalField(
                    max_digits=12,
                    decimal_places=2
                )
            )
        ).order_by('-created_at')[:5]

        context.update({
            'total_sales': total_sales,
            'total_revenue': total_revenue,
            'recent_sales': recent_sales,
        })

        return context