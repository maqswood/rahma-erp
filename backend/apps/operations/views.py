from rest_framework import generics, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from apps.core.permissions import IsOwner, IsOwnerOrAccountant, IsSalesVan, IsBranchManager, BranchAccessMixin
from .models import (
    Purchase, BranchRequest, Delivery, DailyReport,
    ExpenseCategory, Expense, CashCollection
)
from .serializers import (
    PurchaseSerializer, PurchaseWriteSerializer,
    BranchRequestSerializer, DeliverySerializer,
    DailyReportSerializer, ExpenseCategorySerializer,
    ExpenseSerializer, CashCollectionSerializer
)

VALID_TRANSITIONS = {
    Purchase: {'draft': 'submitted', 'submitted': 'approved', 'approved': 'posted'},
    BranchRequest: {'draft': 'submitted', 'submitted': 'approved', 'approved': 'completed'},
    Delivery: {'draft': 'approved', 'approved': 'delivered'},
    Expense: {'draft': 'submitted', 'submitted': 'approved', 'approved': 'posted'},
}

def advance_status(instance, model_class, request):
    transitions = VALID_TRANSITIONS.get(model_class, {})
    next_status = transitions.get(instance.status)
    if not next_status:
        return Response({'detail': f'Cannot advance from status: {instance.status}'}, status=400)
    instance.status = next_status
    instance.updated_by = request.user
    instance.save(update_fields=['status', 'updated_by'])
    return Response({'status': next_status})


class PurchaseListCreateView(generics.ListCreateAPIView):
    queryset = Purchase.objects.select_related('supplier').prefetch_related('items').all()
    filterset_fields = ['status', 'supplier', 'purchase_date']
    search_fields = ['purchase_number', 'invoice_number']

    def get_serializer_class(self):
        return PurchaseWriteSerializer if self.request.method == 'POST' else PurchaseSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsSalesVan()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class PurchaseDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Purchase.objects.select_related('supplier').prefetch_related('items').all()
    serializer_class = PurchaseSerializer
    permission_classes = [IsSalesVan]

    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user)


class PurchaseAdvanceView(generics.GenericAPIView):
    queryset = Purchase.objects.all()
    permission_classes = [IsOwnerOrAccountant]

    def post(self, request, pk):
        instance = self.get_object()
        return advance_status(instance, Purchase, request)


class BranchRequestListCreateView(BranchAccessMixin, generics.ListCreateAPIView):
    serializer_class = BranchRequestSerializer
    search_fields = ['request_number']
    filterset_fields = ['status', 'branch', 'request_date']

    def get_queryset(self):
        qs = BranchRequest.objects.select_related('branch').prefetch_related('items').all()
        branch_filter = self.get_branch_filter(self.request)
        return qs.filter(**branch_filter)

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsBranchManager()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class BranchRequestDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = BranchRequest.objects.select_related('branch').prefetch_related('items').all()
    serializer_class = BranchRequestSerializer
    permission_classes = [IsAuthenticated]

    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user)


class BranchRequestAdvanceView(generics.GenericAPIView):
    queryset = BranchRequest.objects.all()
    permission_classes = [IsSalesVan]

    def post(self, request, pk):
        instance = self.get_object()
        return advance_status(instance, BranchRequest, request)


class DeliveryListCreateView(generics.ListCreateAPIView):
    serializer_class = DeliverySerializer
    search_fields = ['delivery_number']
    filterset_fields = ['status', 'branch', 'delivery_date']

    def get_queryset(self):
        return Delivery.objects.select_related('branch', 'request').prefetch_related('items').all()

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsSalesVan()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class DeliveryDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Delivery.objects.select_related('branch').prefetch_related('items').all()
    serializer_class = DeliverySerializer
    permission_classes = [IsSalesVan]


class DeliveryAdvanceView(generics.GenericAPIView):
    queryset = Delivery.objects.all()
    permission_classes = [IsSalesVan]

    def post(self, request, pk):
        instance = self.get_object()
        return advance_status(instance, Delivery, request)


class DailyReportListCreateView(BranchAccessMixin, generics.ListCreateAPIView):
    serializer_class = DailyReportSerializer
    filterset_fields = ['branch', 'report_date']

    def get_queryset(self):
        qs = DailyReport.objects.select_related('branch').all()
        return qs.filter(**self.get_branch_filter(self.request))

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsBranchManager()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class DailyReportDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = DailyReport.objects.select_related('branch').all()
    serializer_class = DailyReportSerializer
    permission_classes = [IsBranchManager]


class ExpenseCategoryListCreateView(generics.ListCreateAPIView):
    queryset = ExpenseCategory.objects.all()
    serializer_class = ExpenseCategorySerializer
    permission_classes = [IsOwnerOrAccountant]


class ExpenseCategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = ExpenseCategory.objects.all()
    serializer_class = ExpenseCategorySerializer
    permission_classes = [IsOwner]


class ExpenseListCreateView(BranchAccessMixin, generics.ListCreateAPIView):
    serializer_class = ExpenseSerializer
    filterset_fields = ['branch', 'status', 'expense_date', 'expense_category']
    search_fields = ['expense_number', 'description']

    def get_queryset(self):
        qs = Expense.objects.select_related('branch', 'expense_category').all()
        return qs.filter(**self.get_branch_filter(self.request))

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsBranchManager()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class ExpenseDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Expense.objects.select_related('branch', 'expense_category').all()
    serializer_class = ExpenseSerializer
    permission_classes = [IsBranchManager]


class ExpenseAdvanceView(generics.GenericAPIView):
    queryset = Expense.objects.all()
    permission_classes = [IsOwnerOrAccountant]

    def post(self, request, pk):
        instance = self.get_object()
        return advance_status(instance, Expense, request)


class CashCollectionListCreateView(BranchAccessMixin, generics.ListCreateAPIView):
    serializer_class = CashCollectionSerializer
    filterset_fields = ['branch', 'collection_date']
    search_fields = ['collection_number', 'collector_name', 'receipt_number']

    def get_queryset(self):
        qs = CashCollection.objects.select_related('branch').all()
        return qs.filter(**self.get_branch_filter(self.request))

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class CashCollectionDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = CashCollection.objects.select_related('branch').all()
    serializer_class = CashCollectionSerializer
    permission_classes = [IsOwnerOrAccountant]


# ── Inventory Views ──────────────────────────────────────────────────────────
from rest_framework.views import APIView as _APIView
from django.db.models import Sum as _Sum, F as _F
from .models import InventoryLedger as _InventoryLedger
from apps.products.models import Product as _Product


class InventoryStockView(_APIView):
    """Current stock balance per product (latest ledger entry per product)."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        from django.db.models import OuterRef, Subquery
        latest = _InventoryLedger.objects.filter(
            product=OuterRef('pk')
        ).order_by('-transaction_date', '-id').values('balance')[:1]

        products = _Product.objects.filter(is_active=True).annotate(
            current_stock=Subquery(latest)
        ).values('id', 'product_code', 'name', 'current_stock', 'minimum_stock')

        from django.db.models import Subquery
        return Response(list(products))


class InventoryLedgerView(generics.ListAPIView):
    """Full ledger history, filterable by product."""
    permission_classes = [IsAuthenticated]
    filterset_fields = ['product', 'transaction_type', 'transaction_date']

    def get_queryset(self):
        return _InventoryLedger.objects.select_related('product').all()

    def get_serializer_class(self):
        from rest_framework import serializers

        class LedgerSerializer(serializers.ModelSerializer):
            product_name = serializers.CharField(source='product.name', read_only=True)
            product_code = serializers.CharField(source='product.product_code', read_only=True)
            class Meta:
                model = _InventoryLedger
                fields = '__all__'
        return LedgerSerializer
