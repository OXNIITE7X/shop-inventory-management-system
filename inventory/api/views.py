from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateAPIView,
    DestroyAPIView
    )
from inventory.models import Product, Category
from .serializers import ProductSerializer, CategorySerializer
from .permissions import IsManagerOrReadOnly

class ProductListCreateAPIView(ListCreateAPIView):
    queryset = Product.objects.filter(is_active=True)
    serializer_class = ProductSerializer
    permission_classes = [IsManagerOrReadOnly]

class CategoryListCreateAPIView(ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsManagerOrReadOnly]

class ProductDetailAPIView(RetrieveUpdateAPIView):
    queryset = Product.objects.filter(is_active=True)
    serializer_class = ProductSerializer
    permission_classes = [IsManagerOrReadOnly]

class ProductArchiveAPIView(DestroyAPIView):
    queryset = Product.objects.filter(is_active=True)
    serializer_class = ProductSerializer
    permission_classes = [IsManagerOrReadOnly]

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save()