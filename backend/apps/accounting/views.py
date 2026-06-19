from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from apps.core.permissions import IsOwnerOrAccountant, IsOwner
from .models import AccountType, Account, BankAccount, BankTransaction, JournalEntry
from .serializers import (
    AccountTypeSerializer, AccountSerializer, BankAccountSerializer,
    BankTransactionSerializer, JournalEntrySerializer, JournalEntryWriteSerializer
)

class AccountTypeListCreateView(generics.ListCreateAPIView):
    queryset = AccountType.objects.all()
    serializer_class = AccountTypeSerializer
    permission_classes = [IsOwnerOrAccountant]

class AccountListCreateView(generics.ListCreateAPIView):
    queryset = Account.objects.select_related('account_type', 'parent_account').all()
    serializer_class = AccountSerializer
    permission_classes = [IsOwnerOrAccountant]
    search_fields = ['account_code', 'account_name']
    filterset_fields = ['account_type', 'is_control_account', 'is_active']

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class AccountDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Account.objects.all()
    serializer_class = AccountSerializer
    permission_classes = [IsOwnerOrAccountant]

class JournalEntryListCreateView(generics.ListCreateAPIView):
    queryset = JournalEntry.objects.prefetch_related('lines__account', 'lines__branch').all()
    filterset_fields = ['is_posted', 'entry_date', 'reference_type']
    search_fields = ['voucher_number', 'description']
    permission_classes = [IsOwnerOrAccountant]

    def get_serializer_class(self):
        return JournalEntryWriteSerializer if self.request.method == 'POST' else JournalEntrySerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class JournalEntryDetailView(generics.RetrieveUpdateAPIView):
    queryset = JournalEntry.objects.prefetch_related('lines').all()
    serializer_class = JournalEntrySerializer
    permission_classes = [IsOwnerOrAccountant]

class BankAccountListCreateView(generics.ListCreateAPIView):
    queryset = BankAccount.objects.all()
    serializer_class = BankAccountSerializer
    permission_classes = [IsOwnerOrAccountant]

class BankAccountDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = BankAccount.objects.all()
    serializer_class = BankAccountSerializer
    permission_classes = [IsOwner]

class BankTransactionListCreateView(generics.ListCreateAPIView):
    queryset = BankTransaction.objects.select_related('bank_account').all()
    serializer_class = BankTransactionSerializer
    filterset_fields = ['bank_account', 'transaction_type', 'transaction_date']
    permission_classes = [IsOwnerOrAccountant]

class BankTransactionDetailView(generics.RetrieveAPIView):
    queryset = BankTransaction.objects.all()
    serializer_class = BankTransactionSerializer
    permission_classes = [IsOwnerOrAccountant]
