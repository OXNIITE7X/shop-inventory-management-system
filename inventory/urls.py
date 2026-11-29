from django.urls import path
from . import views

urlpatterns = [
    # Product management
    path(
        'products/',
        views.ProductListView.as_view(),
        name='product_list'
    ),
    path(
        'products/add/',
        views.ProductCreateView.as_view(),
        name='product_create'
    ),
    path(
        'products/<int:pk>/edit/',
        views.ProductUpdateView.as_view(),
        name='product_update'
    ),
    path(
        'products/<int:pk>/archive/',
        views.ProductArchiveView.as_view(),
        name='product_archive'
    ),
    path(
        'products/<int:pk>/',
        views.ProductDetailView.as_view(),
        name='product_detail'
    ),

    # Stock management
    path(
        'products/<int:pk>/receive-stock/',
        views.ReceiveStockView.as_view(),
        name='receive_stock'
    ),
    path(
        'products/<int:pk>/adjust-stock/',
        views.AdjustStockView.as_view(),
        name='adjust_stock'
    ),
    path(
        'products/<int:pk>/restore/',
        views.ProductRestoreView.as_view(),
        name='product_restore'
    ),
    path(
        'products/<int:pk>/delete/',
        views.ProductDeleteView.as_view(),
        name='product_delete'
    )
]