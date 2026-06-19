from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from apps.core.permissions import IsOwner, IsOwnerOrAccountant
from .models import Unit, Category, Product
from .serializers import UnitSerializer, CategorySerializer, ProductSerializer

class UnitListCreateView(generics.ListCreateAPIView):
    queryset = Unit.objects.all()
    serializer_class = UnitSerializer
    permission_classes = [IsAuthenticated]
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class UnitDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Unit.objects.all()
    serializer_class = UnitSerializer
    permission_classes = [IsOwner]

class CategoryListCreateView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]
    search_fields = ['name']
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsOwner]

class ProductListCreateView(generics.ListCreateAPIView):
    queryset = Product.objects.select_related('category', 'unit').all()
    serializer_class = ProductSerializer
    search_fields = ['name', 'product_code']
    filterset_fields = ['category', 'status']

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsOwner()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.select_related('category', 'unit').all()
    serializer_class = ProductSerializer
    permission_classes = [IsOwner]

    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user)
