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

from .views import TrialBalanceView, ProfitAndLossView, GeneralLedgerView
urlpatterns += [
    path('trial-balance/', TrialBalanceView.as_view()),
    path('profit-and-loss/', ProfitAndLossView.as_view()),
    path('ledger/', GeneralLedgerView.as_view()),
]

from .views import BalanceSheetView
urlpatterns += [
    path('balance-sheet/', BalanceSheetView.as_view()),
]

from .views import FiscalPeriodListCreateView, FiscalPeriodCloseView, FiscalPeriodReopenView
urlpatterns += [
    path('fiscal-periods/', FiscalPeriodListCreateView.as_view()),
    path('fiscal-periods/<int:pk>/close/', FiscalPeriodCloseView.as_view()),
    path('fiscal-periods/<int:pk>/reopen/', FiscalPeriodReopenView.as_view()),
]

from .views import (BankStatementLineListCreateView, MatchStatementLineView,
    UnmatchStatementLineView, IgnoreStatementLineView, ReconciliationSummaryView)
urlpatterns += [
    path('bank-reconciliation/lines/', BankStatementLineListCreateView.as_view()),
    path('bank-reconciliation/lines/<int:pk>/match/',    MatchStatementLineView.as_view()),
    path('bank-reconciliation/lines/<int:pk>/unmatch/',  UnmatchStatementLineView.as_view()),
    path('bank-reconciliation/lines/<int:pk>/ignore/',   IgnoreStatementLineView.as_view()),
    path('bank-reconciliation/summary/', ReconciliationSummaryView.as_view()),
]
