from django.urls import path
from . import views

urlpatterns = [
    path('', views.SaleListView.as_view(), name='sale_list'),
    path('new/', views.SaleCreateView.as_view(), name='sale_create'),
    path('<int:pk>/', views.SaleDetailView.as_view(), name='sale_detail'),
    path('<int:pk>/cancel/', views.SaleCancelView.as_view(), name='sale_cancel'),
]