from django.db import models
from apps.core.models import BaseModel
from apps.branches.models import Branch

class AccountType(BaseModel):
    TYPES = [
        ('asset', 'Asset'), ('liability', 'Liability'),
        ('equity', 'Equity'), ('income', 'Income'), ('expense', 'Expense'),
    ]
    name = models.CharField(max_length=50, choices=TYPES, unique=True)
    class Meta:
        db_table = 'account_types'
    def __str__(self):
        return self.name

class Account(BaseModel):
    account_code = models.CharField(max_length=20, unique=True)
    account_name = models.CharField(max_length=255)
    account_type = models.ForeignKey(AccountType, on_delete=models.PROTECT, related_name='accounts')
    parent_account = models.ForeignKey('self', null=True, blank=True, on_delete=models.PROTECT, related_name='children')
    is_control_account = models.BooleanField(default=False)

    class Meta:
        db_table = 'accounts'
        ordering = ['account_code']

    def __str__(self):
        return f'{self.account_code} — {self.account_name}'

class BankAccount(BaseModel):
    bank_name = models.CharField(max_length=255)
    account_name = models.CharField(max_length=255)
    account_number = models.CharField(max_length=50)
    iban = models.CharField(max_length=34, blank=True)
    currency = models.CharField(max_length=10, default='SAR')

    class Meta:
        db_table = 'bank_accounts'

    def __str__(self):
        return f'{self.bank_name} — {self.account_number}'

class BankTransaction(models.Model):
    TYPES = [('deposit', 'Deposit'), ('withdrawal', 'Withdrawal'), ('transfer', 'Transfer')]
    bank_account = models.ForeignKey(BankAccount, on_delete=models.PROTECT, related_name='transactions')
    transaction_date = models.DateField()
    transaction_type = models.CharField(max_length=20, choices=TYPES)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    reference = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'bank_transactions'
        ordering = ['-transaction_date']

class JournalEntry(BaseModel):
    voucher_number = models.CharField(max_length=50, unique=True)
    entry_date = models.DateField()
    description = models.TextField()
    reference_type = models.CharField(max_length=50, blank=True)
    reference_id = models.CharField(max_length=100, blank=True)
    is_posted = models.BooleanField(default=False)

    class Meta:
        db_table = 'journal_entries'
        ordering = ['-entry_date', '-created_at']
        verbose_name_plural = 'journal entries'

    def __str__(self):
        return self.voucher_number

    def is_balanced(self):
        lines = self.lines.all()
        total_debit = sum(l.debit for l in lines)
        total_credit = sum(l.credit for l in lines)
        return total_debit == total_credit

class JournalEntryLine(models.Model):
    journal_entry = models.ForeignKey(JournalEntry, on_delete=models.CASCADE, related_name='lines')
    account = models.ForeignKey(Account, on_delete=models.PROTECT)
    branch = models.ForeignKey(Branch, null=True, blank=True, on_delete=models.SET_NULL)
    debit = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    credit = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    description = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = 'journal_entry_lines'
