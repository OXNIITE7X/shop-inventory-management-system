"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from django.contrib import admin
from django.urls import path, include
from accounts import views as account_views
from inventory.api import views as api_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', account_views.home, name='home'),
    path('', include('inventory.urls')),
    path('sales/', include('sales.urls')),
    path('reports/', include('reports.urls')),
    path('accounts/', include('accounts.urls')),
    path(
        'api/auth/token/',
        TokenObtainPairView.as_view(),
        name='token_obtain_pair'
    ),
    path(
        'api/auth/token/refresh/',
        TokenRefreshView.as_view(),
        name='token_refresh'
    ),
    path('api/products/', api_views.ProductListCreateAPIView.as_view(), name='api_product_list'),
    path('api/categories/', api_views.CategoryListCreateAPIView.as_view(), name='api_category_list'),
    path(
        'api/products/<int:pk>/',
        api_views.ProductDetailAPIView.as_view(),
        name='api_product_detail'
    ),
    path(
        'api/products/<int:pk>/archive/',
        api_views.ProductArchiveAPIView.as_view(),
        name='api_product_archive'
    )
]
