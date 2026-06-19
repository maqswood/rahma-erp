from django.urls import path
from .views import SupplierListCreateView, SupplierDetailView
urlpatterns = [
    path('', SupplierListCreateView.as_view(), name='supplier_list'),
    path('<uuid:pk>/', SupplierDetailView.as_view(), name='supplier_detail'),
]
