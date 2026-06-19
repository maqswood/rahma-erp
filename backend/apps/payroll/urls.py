from django.urls import path
from .views import PayrollRunListCreateView, PayrollRunDetailView, GenerateSlipsView, PaySlipDetailView
urlpatterns = [
    path('', PayrollRunListCreateView.as_view()),
    path('<uuid:pk>/', PayrollRunDetailView.as_view()),
    path('<uuid:pk>/generate-slips/', GenerateSlipsView.as_view()),
    path('slips/<int:pk>/', PaySlipDetailView.as_view()),
]
