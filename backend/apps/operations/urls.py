from django.urls import path
from .views import (
    PurchaseListCreateView, PurchaseDetailView, PurchaseAdvanceView,
    BranchRequestListCreateView, BranchRequestDetailView, BranchRequestAdvanceView,
    DeliveryListCreateView, DeliveryDetailView, DeliveryAdvanceView,
    DailyReportListCreateView, DailyReportDetailView,
    ExpenseCategoryListCreateView, ExpenseCategoryDetailView,
    ExpenseListCreateView, ExpenseDetailView, ExpenseAdvanceView,
    CashCollectionListCreateView, CashCollectionDetailView,
)
urlpatterns = [
    path('purchases/', PurchaseListCreateView.as_view()),
    path('purchases/<uuid:pk>/', PurchaseDetailView.as_view()),
    path('purchases/<uuid:pk>/advance/', PurchaseAdvanceView.as_view()),

    path('requests/', BranchRequestListCreateView.as_view()),
    path('requests/<uuid:pk>/', BranchRequestDetailView.as_view()),
    path('requests/<uuid:pk>/advance/', BranchRequestAdvanceView.as_view()),

    path('deliveries/', DeliveryListCreateView.as_view()),
    path('deliveries/<uuid:pk>/', DeliveryDetailView.as_view()),
    path('deliveries/<uuid:pk>/advance/', DeliveryAdvanceView.as_view()),

    path('daily-reports/', DailyReportListCreateView.as_view()),
    path('daily-reports/<uuid:pk>/', DailyReportDetailView.as_view()),

    path('expense-categories/', ExpenseCategoryListCreateView.as_view()),
    path('expense-categories/<uuid:pk>/', ExpenseCategoryDetailView.as_view()),
    path('expenses/', ExpenseListCreateView.as_view()),
    path('expenses/<uuid:pk>/', ExpenseDetailView.as_view()),
    path('expenses/<uuid:pk>/advance/', ExpenseAdvanceView.as_view()),

    path('cash-collections/', CashCollectionListCreateView.as_view()),
    path('cash-collections/<uuid:pk>/', CashCollectionDetailView.as_view()),
]

from .views import InventoryStockView, InventoryLedgerView
urlpatterns += [
    path('inventory/stock/', InventoryStockView.as_view()),
    path('inventory/ledger/', InventoryLedgerView.as_view()),
]

from .pdf_views import DeliveryNotePDFView, PurchaseOrderPDFView
urlpatterns += [
    path('deliveries/<uuid:pk>/pdf/', DeliveryNotePDFView.as_view()),
    path('purchases/<uuid:pk>/pdf/', PurchaseOrderPDFView.as_view()),
]

from .views import (
    ExternalCustomerListCreateView, ExternalCustomerDetailView,
    ExternalSaleListCreateView, ExternalSaleDetailView, ExternalSaleConfirmView,
    InventoryAdjustmentListCreateView, InventoryAdjustmentDetailView,
    SupplierPaymentListCreateView, SupplierPaymentDetailView,
)
urlpatterns += [
    path('external-customers/', ExternalCustomerListCreateView.as_view()),
    path('external-customers/<uuid:pk>/', ExternalCustomerDetailView.as_view()),
    path('external-sales/', ExternalSaleListCreateView.as_view()),
    path('external-sales/<uuid:pk>/', ExternalSaleDetailView.as_view()),
    path('external-sales/<uuid:pk>/confirm/', ExternalSaleConfirmView.as_view()),
    path('inventory/adjustments/', InventoryAdjustmentListCreateView.as_view()),
    path('inventory/adjustments/<uuid:pk>/', InventoryAdjustmentDetailView.as_view()),
    path('supplier-payments/', SupplierPaymentListCreateView.as_view()),
    path('supplier-payments/<uuid:pk>/', SupplierPaymentDetailView.as_view()),
]

from .views import InventoryValuationView
urlpatterns += [
    path('inventory/valuation/', InventoryValuationView.as_view()),
]

from .views import PurchaseReturnListCreateView, PurchaseReturnDetailView, PurchaseReturnPostView
urlpatterns += [
    path('purchase-returns/', PurchaseReturnListCreateView.as_view()),
    path('purchase-returns/<uuid:pk>/', PurchaseReturnDetailView.as_view()),
    path('purchase-returns/<uuid:pk>/post/', PurchaseReturnPostView.as_view()),
]
