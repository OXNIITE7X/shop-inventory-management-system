from django.urls import path
from django.contrib.auth import views as auth_views
from django.contrib.auth.forms import AuthenticationForm
from . import views

urlpatterns = [
    path(
        'manager/',
        views.ManagerDashboardView.as_view(),
        name='manager_dashboard'
    ),

    path(
        'cashier/',
        views.CashierDashboardView.as_view(),
        name='cashier_dashboard'
    ),

    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='accounts/login.html',
            authentication_form=AuthenticationForm,
        ),
        name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),
]
