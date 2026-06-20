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
