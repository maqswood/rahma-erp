from django.urls import path
from .views import PurchaseReportView, SalesReportView, ExpenseReportView, CashFlowReportView, BranchPerformanceReportView
urlpatterns = [
    path('purchases/', PurchaseReportView.as_view()),
    path('sales/', SalesReportView.as_view()),
    path('expenses/', ExpenseReportView.as_view()),
    path('cash-flow/', CashFlowReportView.as_view()),
    path('branch-performance/', BranchPerformanceReportView.as_view()),
]
from .views import ARAgingReportView, ARAgingPDFView
urlpatterns += [
    path('ar-aging/', ARAgingReportView.as_view()),
    path('ar-aging/pdf/', ARAgingPDFView.as_view()),
]

from .views import (
    BranchProfitabilityView, SalesVanProfitabilityView,
    ConsolidatedProfitView, TopProductsView, TopSuppliersView,
    InventorySummaryReportView,
)
urlpatterns += [
    path('branch-profitability/', BranchProfitabilityView.as_view()),
    path('sales-van-profitability/', SalesVanProfitabilityView.as_view()),
    path('consolidated-profit/', ConsolidatedProfitView.as_view()),
    path('top-products/', TopProductsView.as_view()),
    path('top-suppliers/', TopSuppliersView.as_view()),
    path('inventory-summary/', InventorySummaryReportView.as_view()),
]
