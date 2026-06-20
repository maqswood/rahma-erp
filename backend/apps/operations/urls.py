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
