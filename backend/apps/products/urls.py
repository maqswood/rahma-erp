from django.urls import path
from .views import (
    UnitListCreateView, UnitDetailView,
    CategoryListCreateView, CategoryDetailView,
    ProductListCreateView, ProductDetailView,
)
urlpatterns = [
    path('units/', UnitListCreateView.as_view(), name='unit_list'),
    path('units/<uuid:pk>/', UnitDetailView.as_view(), name='unit_detail'),
    path('categories/', CategoryListCreateView.as_view(), name='category_list'),
    path('categories/<uuid:pk>/', CategoryDetailView.as_view(), name='category_detail'),
    path('', ProductListCreateView.as_view(), name='product_list'),
    path('<uuid:pk>/', ProductDetailView.as_view(), name='product_detail'),
]
