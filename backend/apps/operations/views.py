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


# ── External Sales Views ─────────────────────────────────────────────────────
class ExternalCustomerListCreateView(generics.ListCreateAPIView):
    queryset = ExternalCustomer.objects.all()
    permission_classes = [IsAuthenticated]
    search_fields = ['name', 'phone']

    def get_serializer_class(self):
        from .serializers import ExternalCustomerSerializer
        return ExternalCustomerSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class ExternalCustomerDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = ExternalCustomer.objects.all()
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        from .serializers import ExternalCustomerSerializer
        return ExternalCustomerSerializer


class ExternalSaleListCreateView(generics.ListCreateAPIView):
    queryset = ExternalSale.objects.select_related('customer').prefetch_related('items').all()
    filterset_fields = ['status', 'sale_date']
    search_fields = ['sale_number']
    permission_classes = [IsSalesVan]

    def get_serializer_class(self):
        from .serializers import ExternalSaleWriteSerializer, ExternalSaleSerializer
        return ExternalSaleWriteSerializer if self.request.method == 'POST' else ExternalSaleSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class ExternalSaleDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = ExternalSale.objects.select_related('customer').prefetch_related('items').all()
    permission_classes = [IsSalesVan]

    def get_serializer_class(self):
        from .serializers import ExternalSaleSerializer
        return ExternalSaleSerializer


class ExternalSaleConfirmView(generics.GenericAPIView):
    queryset = ExternalSale.objects.all()
    permission_classes = [IsSalesVan]

    def post(self, request, pk):
        sale = self.get_object()
        if sale.status != 'draft':
            return Response({'detail': f'Cannot confirm from status: {sale.status}'}, status=400)
        # Deduct inventory
        from .models import InventoryLedger
        import datetime
        for item in sale.items.select_related('product').all():
            from django.db.models import OuterRef, Subquery
            last = InventoryLedger.objects.filter(
                product=item.product
            ).order_by('-transaction_date', '-id').first()
            bal = last.balance if last else 0
            InventoryLedger.objects.create(
                product=item.product,
                transaction_type='delivery',
                reference_id=sale.sale_number,
                qty_in=0,
                qty_out=item.quantity,
                balance=max(bal - item.quantity, 0),
                transaction_date=sale.sale_date,
            )
        sale.status = 'confirmed'
        sale.updated_by = request.user
        sale.save(update_fields=['status', 'updated_by'])
        # Post accounting: Dr AR/Cash, Cr External Sales Revenue
        try:
            from apps.accounting.services import _next_voucher, _get_account
            from apps.accounting.models import JournalEntry, JournalEntryLine
            from decimal import Decimal
            amount = Decimal(str(sale.total_amount))
            entry = JournalEntry.objects.create(
                voucher_number=_next_voucher('EXS'),
                entry_date=sale.sale_date,
                description=f'External sale {sale.sale_number}',
                reference_type='external_sale',
                reference_id=str(sale.id),
                is_posted=True,
                created_by=request.user,
            )
            JournalEntryLine.objects.bulk_create([
                JournalEntryLine(journal_entry=entry, account=_get_account('1000'), debit=amount, credit=0),
                JournalEntryLine(journal_entry=entry, account=_get_account('4100'), debit=0, credit=amount),
            ])
        except Exception:
            pass
        return Response({'status': 'confirmed'})


# ── Inventory Adjustment Views ───────────────────────────────────────────────
class InventoryAdjustmentListCreateView(generics.ListCreateAPIView):
    queryset = InventoryAdjustment.objects.select_related('product').all()
    permission_classes = [IsSalesVan]
    filterset_fields = ['product', 'reason', 'adjustment_date']

    def get_serializer_class(self):
        from .serializers import InventoryAdjustmentSerializer
        return InventoryAdjustmentSerializer

    def perform_create(self, serializer):
        from .models import InventoryLedger
        import datetime
        adj = serializer.save(created_by=self.request.user)
        # Post to ledger
        qty_change = float(adj.qty_change)
        InventoryLedger.objects.create(
            product=adj.product,
            transaction_type='adjustment',
            reference_id=adj.adjustment_number,
            qty_in=max(qty_change, 0),
            qty_out=max(-qty_change, 0),
            balance=float(adj.qty_after),
            transaction_date=adj.adjustment_date,
        )


class InventoryAdjustmentDetailView(generics.RetrieveAPIView):
    queryset = InventoryAdjustment.objects.select_related('product').all()
    permission_classes = [IsSalesVan]

    def get_serializer_class(self):
        from .serializers import InventoryAdjustmentSerializer
        return InventoryAdjustmentSerializer


# ── Supplier Payment Views ───────────────────────────────────────────────────
class SupplierPaymentListCreateView(generics.ListCreateAPIView):
    queryset = SupplierPayment.objects.select_related('supplier', 'purchase').all()
    permission_classes = [IsOwnerOrAccountant]
    filterset_fields = ['supplier', 'payment_date', 'payment_method']
    search_fields = ['payment_number', 'reference']

    def get_serializer_class(self):
        from .serializers import SupplierPaymentSerializer
        return SupplierPaymentSerializer

    def perform_create(self, serializer):
        payment = serializer.save(created_by=self.request.user)
        # Post accounting: Dr Accounts Payable, Cr Cash/Bank
        try:
            from apps.accounting.services import _next_voucher, _get_account
            from apps.accounting.models import JournalEntry, JournalEntryLine
            from decimal import Decimal
            amount = Decimal(str(payment.amount))
            cr_account = _get_account('1010') if payment.payment_method == 'bank_transfer' else _get_account('1000')
            entry = JournalEntry.objects.create(
                voucher_number=_next_voucher('SPY'),
                entry_date=payment.payment_date,
                description=f'Supplier payment {payment.payment_number} — {payment.supplier.name}',
                reference_type='supplier_payment',
                reference_id=str(payment.id),
                is_posted=True,
                created_by=self.request.user,
            )
            JournalEntryLine.objects.bulk_create([
                JournalEntryLine(journal_entry=entry, account=_get_account('2000'), debit=amount, credit=0),
                JournalEntryLine(journal_entry=entry, account=cr_account, debit=0, credit=amount),
            ])
        except Exception:
            pass


class SupplierPaymentDetailView(generics.RetrieveAPIView):
    queryset = SupplierPayment.objects.select_related('supplier', 'purchase').all()
    permission_classes = [IsOwnerOrAccountant]

    def get_serializer_class(self):
        from .serializers import SupplierPaymentSerializer
        return SupplierPaymentSerializer


class InventoryValuationView(_APIView):
    """GET /api/v1/operations/inventory/valuation/ — stock × WAC per product"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        from .wac import get_inventory_valuation
        data = get_inventory_valuation()
        total_value = sum(r['total_value'] for r in data)
        return Response({'products': data, 'total_inventory_value': total_value})


# ── Purchase Return Views ─────────────────────────────────────────────────────
class PurchaseReturnListCreateView(generics.ListCreateAPIView):
    queryset = PurchaseReturn.objects.select_related('purchase__supplier').prefetch_related('items').all()
    permission_classes = [IsSalesVan]
    filterset_fields = ['status', 'return_date']

    def get_serializer_class(self):
        from .serializers import PurchaseReturnWriteSerializer, PurchaseReturnSerializer
        return PurchaseReturnWriteSerializer if self.request.method == 'POST' else PurchaseReturnSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class PurchaseReturnDetailView(generics.RetrieveUpdateAPIView):
    queryset = PurchaseReturn.objects.select_related('purchase').prefetch_related('items').all()
    permission_classes = [IsSalesVan]

    def get_serializer_class(self):
        from .serializers import PurchaseReturnSerializer
        return PurchaseReturnSerializer


class PurchaseReturnPostView(generics.GenericAPIView):
    """POST /api/v1/operations/purchase-returns/<id>/post/ — approve + reverse inventory"""
    queryset = PurchaseReturn.objects.all()
    permission_classes = [IsOwnerOrAccountant]

    def post(self, request, pk):
        pr = self.get_object()
        if pr.status == 'posted':
            return Response({'detail': 'Already posted.'}, status=400)

        # Reverse inventory ledger
        from .models import InventoryLedger
        from decimal import Decimal
        for item in pr.items.select_related('product').all():
            from .wac import _latest_balance
            bal = _latest_balance(item.product_id)
            InventoryLedger.objects.create(
                product=item.product,
                transaction_type='return',
                reference_id=pr.return_number,
                qty_in=0,
                qty_out=item.quantity,
                balance=max(float(bal) - float(item.quantity), 0),
                unit_cost=item.unit_cost,
                transaction_date=pr.return_date,
            )

        # Post accounting: Dr AP (reduce what we owe), Cr Inventory
        try:
            from apps.accounting.services import _next_voucher, _get_account
            from apps.accounting.models import JournalEntry, JournalEntryLine
            amount = Decimal(str(pr.total_amount))
            entry = JournalEntry.objects.create(
                voucher_number=_next_voucher('PRN'),
                entry_date=pr.return_date,
                description=f'Purchase return {pr.return_number}',
                reference_type='purchase_return',
                reference_id=str(pr.id),
                is_posted=True,
                created_by=request.user,
            )
            JournalEntryLine.objects.bulk_create([
                JournalEntryLine(journal_entry=entry, account=_get_account('2000'), debit=amount,  credit=0),
                JournalEntryLine(journal_entry=entry, account=_get_account('1200'), debit=0,       credit=amount),
            ])
        except Exception:
            pass

        pr.status = 'posted'
        pr.updated_by = request.user
        pr.save(update_fields=['status', 'updated_by'])
        return Response({'status': 'posted'})
