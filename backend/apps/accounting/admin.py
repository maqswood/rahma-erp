from django.contrib import admin
from .models import AccountType, Account, BankAccount, BankTransaction, JournalEntry, JournalEntryLine

@admin.register(AccountType)
class AccountTypeAdmin(admin.ModelAdmin):
    list_display = ['name']

@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ['account_code', 'account_name', 'account_type', 'is_control_account']
    list_filter = ['account_type', 'is_control_account']
    search_fields = ['account_code', 'account_name']

class JournalEntryLineInline(admin.TabularInline):
    model = JournalEntryLine
    extra = 2

@admin.register(JournalEntry)
class JournalEntryAdmin(admin.ModelAdmin):
    list_display = ['voucher_number', 'entry_date', 'description', 'is_posted']
    list_filter = ['is_posted']
    inlines = [JournalEntryLineInline]

@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = ['bank_name', 'account_name', 'account_number', 'currency']

@admin.register(BankTransaction)
class BankTransactionAdmin(admin.ModelAdmin):
    list_display = ['bank_account', 'transaction_date', 'transaction_type', 'amount']
    list_filter = ['transaction_type', 'bank_account']

from .models import FiscalPeriod

@admin.register(FiscalPeriod)
class FiscalPeriodAdmin(admin.ModelAdmin):
    list_display = ['year', 'month', 'status', 'closed_at', 'closed_by']
    list_filter = ['status']
    readonly_fields = ['closed_at', 'closed_by']

from .models import BankStatementLine, BankReconciliation

@admin.register(BankStatementLine)
class BankStatementLineAdmin(admin.ModelAdmin):
    list_display = ["bank_account","statement_date","amount","description","status"]
    list_filter  = ["status","bank_account"]

@admin.register(BankReconciliation)
class BankReconciliationAdmin(admin.ModelAdmin):
    list_display = ["bank_account","period_start","period_end","closing_balance","reconciled_at"]
