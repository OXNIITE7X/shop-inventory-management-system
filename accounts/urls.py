from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('manager/', views.manager_dashboard, name='manager_dashboard'),
    path('cashier/', views.cashier_dashboard, name='cashier_dashboard'),

    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='accounts/login.html'
        ),
        name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),
]