"""
AccountingService — auto-posts journal entries for every business transaction.
Called from operations signals when status advances to posted/delivered/paid.
"""
from decimal import Decimal
from django.db import transaction
from .models import Account, JournalEntry, JournalEntryLine


def _get_account(code: str) -> Account:
    try:
        return Account.objects.get(account_code=code)
    except Account.DoesNotExist:
        raise ValueError(f"Account {code} not found. Run seed_data first.")


def _next_voucher(prefix: str) -> str:
    last = JournalEntry.objects.filter(
        voucher_number__startswith=prefix
    ).order_by('-voucher_number').first()
    if last:
        try:
            n = int(last.voucher_number.split('-')[-1]) + 1
        except (ValueError, IndexError):
            n = 1
    else:
        n = 1
    return f"{prefix}-{n:05d}"


@transaction.atomic
def post_purchase_journal(purchase, created_by=None):
    """
    Purchase posted:
      Dr  Inventory (1200)          total_amount
      Cr  Accounts Payable (2000)   total_amount
    """
    if JournalEntry.objects.filter(reference_type='purchase', reference_id=str(purchase.id)).exists():
        return  # already posted
    amount = Decimal(str(purchase.total_amount))
    entry = JournalEntry.objects.create(
        voucher_number=_next_voucher('PUR'),
        entry_date=purchase.purchase_date,
        description=f"Purchase {purchase.purchase_number} — {purchase.supplier.name}",
        reference_type='purchase',
        reference_id=str(purchase.id),
        is_posted=True,
        created_by=created_by,
    )
    JournalEntryLine.objects.bulk_create([
        JournalEntryLine(journal_entry=entry, account=_get_account('1200'), debit=amount,  credit=0),
        JournalEntryLine(journal_entry=entry, account=_get_account('2000'), debit=0,       credit=amount),
    ])
    return entry


@transaction.atomic
def post_delivery_journal(delivery, created_by=None):
    """
    Delivery confirmed:
      Dr  Branch Product Cost (5000)      total_amount
      Cr  Internal Sales Revenue (4000)   total_amount
    And reduce inventory:
      Dr  Cost of Goods Sold (5000)       total_amount
      Cr  Inventory (1200)                total_amount
    """
    if JournalEntry.objects.filter(reference_type='delivery', reference_id=str(delivery.id)).exists():
        return
    amount = Decimal(str(delivery.total_amount))
    entry = JournalEntry.objects.create(
        voucher_number=_next_voucher('DEL'),
        entry_date=delivery.delivery_date,
        description=f"Delivery {delivery.delivery_number} to {delivery.branch.name}",
        reference_type='delivery',
        reference_id=str(delivery.id),
        is_posted=True,
        created_by=created_by,
    )
    JournalEntryLine.objects.bulk_create([
        JournalEntryLine(journal_entry=entry, account=_get_account('5000'), debit=amount,  credit=0,      branch=delivery.branch),
        JournalEntryLine(journal_entry=entry, account=_get_account('4000'), debit=0,       credit=amount),
        JournalEntryLine(journal_entry=entry, account=_get_account('5000'), debit=amount,  credit=0),
        JournalEntryLine(journal_entry=entry, account=_get_account('1200'), debit=0,       credit=amount),
    ])
    return entry


@transaction.atomic
def post_expense_journal(expense, created_by=None):
    """
    Expense posted:
      Dr  Expense account (5900)   amount
      Cr  Cash on Hand (1000)      amount
    """
    if JournalEntry.objects.filter(reference_type='expense', reference_id=str(expense.id)).exists():
        return
    amount = Decimal(str(expense.amount))
    entry = JournalEntry.objects.create(
        voucher_number=_next_voucher('EXP'),
        entry_date=expense.expense_date,
        description=f"Expense {expense.expense_number} — {expense.expense_category.name}",
        reference_type='expense',
        reference_id=str(expense.id),
        is_posted=True,
        created_by=created_by,
    )
    JournalEntryLine.objects.bulk_create([
        JournalEntryLine(journal_entry=entry, account=_get_account('5900'), debit=amount, credit=0,      branch=expense.branch),
        JournalEntryLine(journal_entry=entry, account=_get_account('1000'), debit=0,      credit=amount, branch=expense.branch),
    ])
    return entry


@transaction.atomic
def post_cash_collection_journal(collection, created_by=None):
    """
    Cash collected from branch:
      Dr  Cash on Hand / HO (1000)   amount
      Cr  Branch Cash (1100)         amount
    """
    if JournalEntry.objects.filter(reference_type='cash_collection', reference_id=str(collection.id)).exists():
        return
    amount = Decimal(str(collection.amount))
    entry = JournalEntry.objects.create(
        voucher_number=_next_voucher('CC'),
        entry_date=collection.collection_date,
        description=f"Cash collection {collection.collection_number} from {collection.branch.name}",
        reference_type='cash_collection',
        reference_id=str(collection.id),
        is_posted=True,
        created_by=created_by,
    )
    JournalEntryLine.objects.bulk_create([
        JournalEntryLine(journal_entry=entry, account=_get_account('1000'), debit=amount,  credit=0),
        JournalEntryLine(journal_entry=entry, account=_get_account('1100'), debit=0,       credit=amount, branch=collection.branch),
    ])
    return entry


@transaction.atomic
def post_payroll_journal(payroll_run, created_by=None):
    """
    Payroll paid:
      Dr  Salaries Expense (5100)   total_amount
      Cr  Cash on Hand (1000)       total_amount
    """
    if JournalEntry.objects.filter(reference_type='payroll', reference_id=str(payroll_run.id)).exists():
        return
    amount = Decimal(str(payroll_run.total_amount))
    from django.utils import timezone
    entry = JournalEntry.objects.create(
        voucher_number=_next_voucher('PAY'),
        entry_date=timezone.now().date(),
        description=f"Payroll {payroll_run.run_number} — {payroll_run.period_month:02d}/{payroll_run.period_year}",
        reference_type='payroll',
        reference_id=str(payroll_run.id),
        is_posted=True,
        created_by=created_by,
    )
    JournalEntryLine.objects.bulk_create([
        JournalEntryLine(journal_entry=entry, account=_get_account('5100'), debit=amount, credit=0),
        JournalEntryLine(journal_entry=entry, account=_get_account('1000'), debit=0,      credit=amount),
    ])
    return entry


def get_trial_balance():
    """Return list of {account_code, account_name, account_type, total_debit, total_credit, balance} dicts."""
    from django.db.models import Sum
    from .models import JournalEntryLine, Account
    lines = (
        JournalEntryLine.objects
        .filter(journal_entry__is_posted=True)
        .values('account__account_code', 'account__account_name', 'account__account_type__name')
        .annotate(total_debit=Sum('debit'), total_credit=Sum('credit'))
        .order_by('account__account_code')
    )
    result = []
    for row in lines:
        dr = float(row['total_debit'] or 0)
        cr = float(row['total_credit'] or 0)
        result.append({
            'account_code':  row['account__account_code'],
            'account_name':  row['account__account_name'],
            'account_type':  row['account__account_type__name'],
            'total_debit':   dr,
            'total_credit':  cr,
            'balance':       dr - cr,
        })
    return result


def get_profit_and_loss(date_from=None, date_to=None, branch=None):
    """Compute P&L from posted journal entry lines."""
    from django.db.models import Sum, Q
    from .models import JournalEntryLine
    filters = Q(journal_entry__is_posted=True)
    if date_from:
        filters &= Q(journal_entry__entry_date__gte=date_from)
    if date_to:
        filters &= Q(journal_entry__entry_date__lte=date_to)
    if branch:
        filters &= Q(branch=branch)

    lines = (
        JournalEntryLine.objects.filter(filters)
        .values('account__account_type__name', 'account__account_code', 'account__account_name')
        .annotate(total_debit=Sum('debit'), total_credit=Sum('credit'))
        .order_by('account__account_code')
    )

    income = []
    expenses = []
    total_income = 0
    total_expense = 0

    for row in lines:
        atype = row['account__account_type__name']
        net = float(row['total_credit'] or 0) - float(row['total_debit'] or 0)
        item = {
            'account_code': row['account__account_code'],
            'account_name': row['account__account_name'],
            'amount': abs(net),
        }
        if atype == 'income':
            income.append(item)
            total_income += abs(net)
        elif atype == 'expense':
            expenses.append(item)
            total_expense += abs(net)

    return {
        'income': income,
        'expenses': expenses,
        'total_income': total_income,
        'total_expense': total_expense,
        'net_profit': total_income - total_expense,
    }

@transaction.atomic
def post_closing_entries(fiscal_period, created_by=None):
    """
    Month-end closing entries: zero out income and expense accounts,
    transfer net profit/loss to Retained Earnings (3100).
    Called when a FiscalPeriod is closed.
    """
    from django.db.models import Sum
    from .models import JournalEntryLine, JournalEntry, Account

    # Only close if not already closed
    if JournalEntry.objects.filter(
        reference_type='closing',
        reference_id=str(fiscal_period.id),
        is_posted=True
    ).exists():
        return  # Already closed

    # Get income and expense balances for this period
    period_filter = {
        'journal_entry__is_posted': True,
        'journal_entry__entry_date__year': fiscal_period.year,
        'journal_entry__entry_date__month': fiscal_period.month,
    }

    income_lines = (
        JournalEntryLine.objects
        .filter(**period_filter, account__account_type__name='income')
        .values('account', 'account__account_code', 'account__account_name')
        .annotate(total_debit=Sum('debit'), total_credit=Sum('credit'))
    )

    expense_lines = (
        JournalEntryLine.objects
        .filter(**period_filter, account__account_type__name='expense')
        .values('account', 'account__account_code', 'account__account_name')
        .annotate(total_debit=Sum('debit'), total_credit=Sum('credit'))
    )

    from decimal import Decimal
    lines_to_create = []
    net_income = Decimal('0')
    net_expense = Decimal('0')

    # Reverse income accounts (credit balances → debit to zero)
    for row in income_lines:
        net = Decimal(str(row['total_credit'] or 0)) - Decimal(str(row['total_debit'] or 0))
        if net != 0:
            net_income += net
            lines_to_create.append({
                'account_id': row['account'],
                'debit': net if net > 0 else 0,
                'credit': abs(net) if net < 0 else 0,
                'description': f'Closing entry — {row["account__account_name"]}',
            })

    # Reverse expense accounts (debit balances → credit to zero)
    for row in expense_lines:
        net = Decimal(str(row['total_debit'] or 0)) - Decimal(str(row['total_credit'] or 0))
        if net != 0:
            net_expense += net
            lines_to_create.append({
                'account_id': row['account'],
                'debit': 0,
                'credit': net if net > 0 else 0,
                'description': f'Closing entry — {row["account__account_name"]}',
            })

    if not lines_to_create:
        return  # Nothing to close

    net_profit = net_income - net_expense
    retained_earnings = _get_account('3100')  # Retained Earnings

    # Transfer net profit/loss to retained earnings
    lines_to_create.append({
        'account_id': retained_earnings.id,
        'debit': 0 if net_profit >= 0 else abs(net_profit),
        'credit': net_profit if net_profit >= 0 else 0,
        'description': f'Closing — net {"profit" if net_profit >= 0 else "loss"} transfer',
    })

    from django.utils import timezone
    import calendar
    last_day = calendar.monthrange(fiscal_period.year, fiscal_period.month)[1]
    from datetime import date
    entry_date = date(fiscal_period.year, fiscal_period.month, last_day)

    entry = JournalEntry.objects.create(
        voucher_number=_next_voucher('CLO'),
        entry_date=entry_date,
        description=f'Month-end closing — {fiscal_period.month:02d}/{fiscal_period.year}',
        reference_type='closing',
        reference_id=str(fiscal_period.id),
        is_posted=True,
        fiscal_period=fiscal_period,
        created_by=created_by,
    )

    JournalEntryLine.objects.bulk_create([
        JournalEntryLine(
            journal_entry=entry,
            account_id=line['account_id'],
            debit=line['debit'],
            credit=line['credit'],
            description=line['description'],
        )
        for line in lines_to_create
    ])

    return entry
