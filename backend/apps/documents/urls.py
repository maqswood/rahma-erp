from django.urls import path
from .views import DocumentListCreateView, DocumentDetailView
urlpatterns = [
    path('', DocumentListCreateView.as_view()),
    path('<uuid:pk>/', DocumentDetailView.as_view()),
]
