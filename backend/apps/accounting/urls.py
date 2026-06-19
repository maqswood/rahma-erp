from django.urls import path
from .views import (
    AccountTypeListCreateView, AccountListCreateView, AccountDetailView,
    JournalEntryListCreateView, JournalEntryDetailView,
    BankAccountListCreateView, BankAccountDetailView,
    BankTransactionListCreateView, BankTransactionDetailView,
)
urlpatterns = [
    path('account-types/', AccountTypeListCreateView.as_view()),
    path('accounts/', AccountListCreateView.as_view()),
    path('accounts/<uuid:pk>/', AccountDetailView.as_view()),
    path('journal-entries/', JournalEntryListCreateView.as_view()),
    path('journal-entries/<uuid:pk>/', JournalEntryDetailView.as_view()),
    path('bank-accounts/', BankAccountListCreateView.as_view()),
    path('bank-accounts/<uuid:pk>/', BankAccountDetailView.as_view()),
    path('bank-transactions/', BankTransactionListCreateView.as_view()),
    path('bank-transactions/<int:pk>/', BankTransactionDetailView.as_view()),
]
