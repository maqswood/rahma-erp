from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from apps.core.permissions import IsOwnerOrAccountant, IsOwner
from .models import Supplier
from .serializers import SupplierSerializer

class SupplierListCreateView(generics.ListCreateAPIView):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    search_fields = ['name', 'supplier_code', 'phone', 'email']
    filterset_fields = ['status']

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsOwnerOrAccountant()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class SupplierDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    permission_classes = [IsOwnerOrAccountant]

    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user)
