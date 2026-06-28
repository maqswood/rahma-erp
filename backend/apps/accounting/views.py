from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from apps.core.permissions import IsOwnerOrAccountant, IsOwner
from .models import AccountType, Account, BankAccount, BankTransaction, JournalEntry, FiscalPeriod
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


class TrialBalanceView(APIView):
    """GET /api/v1/accounting/trial-balance/"""
    permission_classes = [IsOwnerOrAccountant]

    def get(self, request):
        from .services import get_trial_balance
        data = get_trial_balance()
        total_debit  = sum(r['total_debit']  for r in data)
        total_credit = sum(r['total_credit'] for r in data)
        return Response({
            'accounts': data,
            'total_debit': total_debit,
            'total_credit': total_credit,
            'is_balanced': abs(total_debit - total_credit) < 0.01,
        })


class ProfitAndLossView(APIView):
    """GET /api/v1/accounting/profit-and-loss/?date_from=&date_to=&branch="""
    permission_classes = [IsOwnerOrAccountant]

    def get(self, request):
        from .services import get_profit_and_loss
        data = get_profit_and_loss(
            date_from=request.query_params.get('date_from'),
            date_to=request.query_params.get('date_to'),
            branch=request.query_params.get('branch'),
        )
        return Response(data)


class GeneralLedgerView(generics.ListAPIView):
    """GET /api/v1/accounting/ledger/?account=<id>"""
    permission_classes = [IsOwnerOrAccountant]
    filterset_fields = ['account', 'branch', 'journal_entry__entry_date']

    def get_queryset(self):
        from .models import JournalEntryLine
        return JournalEntryLine.objects.select_related(
            'account', 'branch', 'journal_entry'
        ).filter(journal_entry__is_posted=True).order_by('journal_entry__entry_date')

    def get_serializer_class(self):
        from rest_framework import serializers
        from .models import JournalEntryLine

        class LedgerLineSerializer(serializers.ModelSerializer):
            account_code  = serializers.CharField(source='account.account_code', read_only=True)
            account_name  = serializers.CharField(source='account.account_name', read_only=True)
            branch_name   = serializers.CharField(source='branch.name', read_only=True, default='')
            entry_date    = serializers.DateField(source='journal_entry.entry_date', read_only=True)
            voucher       = serializers.CharField(source='journal_entry.voucher_number', read_only=True)
            je_description = serializers.CharField(source='journal_entry.description', read_only=True)

            class Meta:
                model = JournalEntryLine
                fields = [
                    'id', 'voucher', 'entry_date', 'je_description',
                    'account_code', 'account_name', 'branch_name',
                    'debit', 'credit', 'description',
                ]
        return LedgerLineSerializer


class BalanceSheetView(APIView):
    """
    GET /api/v1/accounting/balance-sheet/
    Assets = Liabilities + Equity
    Pulled from posted journal entries.
    """
    permission_classes = [IsOwnerOrAccountant]

    def get(self, request):
        from django.db.models import Sum
        from .models import JournalEntryLine

        def get_balances(account_type_name):
            rows = (
                JournalEntryLine.objects
                .filter(journal_entry__is_posted=True,
                        account__account_type__name=account_type_name)
                .values('account__account_code', 'account__account_name')
                .annotate(debit=Sum('debit'), credit=Sum('credit'))
                .order_by('account__account_code')
            )
            result = []
            for r in rows:
                dr = float(r['debit'] or 0)
                cr = float(r['credit'] or 0)
                balance = dr - cr if account_type_name == 'asset' else cr - dr
                result.append({
                    'account_code': r['account__account_code'],
                    'account_name': r['account__account_name'],
                    'balance': balance,
                })
            return result, sum(x['balance'] for x in result)

        assets,      total_assets      = get_balances('asset')
        liabilities, total_liabilities = get_balances('liability')
        equity,      total_equity      = get_balances('equity')

        # Add retained earnings from P&L
        from .services import get_profit_and_loss
        pnl = get_profit_and_loss()
        retained_earnings = pnl['net_profit']
        total_equity += retained_earnings

        return Response({
            'assets':            assets,
            'liabilities':       liabilities,
            'equity':            equity,
            'retained_earnings': retained_earnings,
            'total_assets':      total_assets,
            'total_liabilities': total_liabilities,
            'total_equity':      total_equity,
            'is_balanced':       abs(total_assets - (total_liabilities + total_equity)) < 0.01,
        })



class FiscalPeriodListCreateView(generics.ListCreateAPIView):
    queryset = FiscalPeriod.objects.all()
    permission_classes = [IsOwner]

    def get_serializer_class(self):
        from .serializers import FiscalPeriodSerializer
        return FiscalPeriodSerializer


class FiscalPeriodCloseView(generics.GenericAPIView):
    queryset = FiscalPeriod.objects.all()
    permission_classes = [IsOwner]

    def post(self, request, pk):
        from django.utils import timezone
        period = self.get_object()
        if period.status == 'closed':
            return Response({'detail': f'Period {period.month:02d}/{period.year} is already closed.'}, status=400)
        period.status = 'closed'
        period.closed_at = timezone.now()
        period.closed_by = request.user
        period.notes = request.data.get('notes', '')
        period.save()
        # Auto-post closing journal entries
        try:
            from .services import post_closing_entries
            post_closing_entries(period, created_by=request.user)
        except Exception as e:
            # Closing entries failed — log but don't block the period close
            import logging
            logging.getLogger(__name__).error('Closing entries failed: %s', e)
        return Response({'detail': f'Period {period.month:02d}/{period.year} closed successfully.'})


class FiscalPeriodReopenView(generics.GenericAPIView):
    queryset = FiscalPeriod.objects.all()
    permission_classes = [IsOwner]

    def post(self, request, pk):
        period = self.get_object()
        if period.status == 'open':
            return Response({'detail': 'Period is already open.'}, status=400)
        period.status = 'open'
        period.closed_at = None
        period.closed_by = None
        period.save()
        return Response({'detail': f'Period {period.month:02d}/{period.year} reopened.'})


# ── Bank Reconciliation ──────────────────────────────────────────────────────
from .models import BankStatementLine, BankReconciliation
from rest_framework import serializers as drf_serializers


class BankStatementLineListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/v1/accounting/bank-reconciliation/lines/?bank_account=<id>&status=unmatched
    POST /api/v1/accounting/bank-reconciliation/lines/  — import a single line
    """
    permission_classes = [IsOwnerOrAccountant]
    filterset_fields   = ['bank_account', 'status', 'statement_date']

    def get_queryset(self):
        return BankStatementLine.objects.select_related(
            'bank_account', 'matched_transaction'
        ).all()

    def get_serializer_class(self):
        class S(drf_serializers.ModelSerializer):
            bank_name = drf_serializers.CharField(source='bank_account.bank_name', read_only=True)
            class Meta:
                model  = BankStatementLine
                fields = '__all__'
                read_only_fields = ['status', 'matched_transaction', 'created_at']
        return S


class MatchStatementLineView(generics.GenericAPIView):
    """
    POST /api/v1/accounting/bank-reconciliation/lines/<id>/match/
    Body: { "transaction_id": <int> }
    Marks the statement line as matched to an internal BankTransaction.
    """
    queryset = BankStatementLine.objects.all()
    permission_classes = [IsOwnerOrAccountant]

    def post(self, request, pk):
        line = self.get_object()
        txn_id = request.data.get('transaction_id')
        if not txn_id:
            return Response({'detail': 'transaction_id is required.'}, status=400)
        try:
            txn = BankTransaction.objects.get(pk=txn_id)
        except BankTransaction.DoesNotExist:
            return Response({'detail': 'Transaction not found.'}, status=404)
        line.matched_transaction = txn
        line.status = 'matched'
        line.save(update_fields=['matched_transaction', 'status'])
        return Response({'detail': 'Matched successfully.'})


class UnmatchStatementLineView(generics.GenericAPIView):
    queryset = BankStatementLine.objects.all()
    permission_classes = [IsOwnerOrAccountant]

    def post(self, request, pk):
        line = self.get_object()
        line.matched_transaction = None
        line.status = 'unmatched'
        line.save(update_fields=['matched_transaction', 'status'])
        return Response({'detail': 'Unmatched.'})


class IgnoreStatementLineView(generics.GenericAPIView):
    queryset = BankStatementLine.objects.all()
    permission_classes = [IsOwnerOrAccountant]

    def post(self, request, pk):
        line = self.get_object()
        line.status = 'ignored'
        line.save(update_fields=['status'])
        return Response({'detail': 'Line ignored.'})


class ReconciliationSummaryView(APIView):
    """
    GET /api/v1/accounting/bank-reconciliation/summary/?bank_account=<id>
    Returns counts and totals for matched/unmatched/ignored lines.
    """
    permission_classes = [IsOwnerOrAccountant]

    def get(self, request):
        from django.db.models import Sum, Count
        bank_account = request.query_params.get('bank_account')
        qs = BankStatementLine.objects.all()
        if bank_account:
            qs = qs.filter(bank_account=bank_account)

        summary = qs.values('status').annotate(
            count=Count('id'),
            total=Sum('amount')
        )

        result = {row['status']: {'count': row['count'], 'total': float(row['total'] or 0)}
                  for row in summary}
        unmatched_total = result.get('unmatched', {}).get('total', 0)
        matched_total   = result.get('matched',   {}).get('total', 0)

        return Response({
            'bank_account': bank_account,
            'unmatched': result.get('unmatched', {'count': 0, 'total': 0}),
            'matched':   result.get('matched',   {'count': 0, 'total': 0}),
            'ignored':   result.get('ignored',   {'count': 0, 'total': 0}),
            'difference': matched_total - unmatched_total,
        })
