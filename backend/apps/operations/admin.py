from django.contrib import admin
from .models import (Purchase, PurchaseItem, BranchRequest, BranchRequestItem,
    Delivery, DeliveryItem, DailyReport, ExpenseCategory, Expense, CashCollection, InventoryLedger)

class PurchaseItemInline(admin.TabularInline):
    model = PurchaseItem
    extra = 1

@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ['purchase_number', 'supplier', 'purchase_date', 'total_amount', 'status']
    list_filter = ['status']
    inlines = [PurchaseItemInline]

class DeliveryItemInline(admin.TabularInline):
    model = DeliveryItem
    extra = 1

@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = ['delivery_number', 'branch', 'delivery_date', 'total_amount', 'status']
    list_filter = ['status', 'branch']
    inlines = [DeliveryItemInline]

@admin.register(DailyReport)
class DailyReportAdmin(admin.ModelAdmin):
    list_display = ['report_date', 'branch', 'cash_sales', 'pos_sales', 'expenses']
    list_filter = ['branch']
    date_hierarchy = 'report_date'

@admin.register(ExpenseCategory)
class ExpenseCategoryAdmin(admin.ModelAdmin):
    list_display = ['name']

@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ['expense_number', 'branch', 'expense_category', 'expense_date', 'amount', 'status']
    list_filter = ['status', 'branch', 'expense_category']

@admin.register(CashCollection)
class CashCollectionAdmin(admin.ModelAdmin):
    list_display = ['collection_number', 'branch', 'collection_date', 'amount', 'collector_name']
    list_filter = ['branch']

@admin.register(InventoryLedger)
class InventoryLedgerAdmin(admin.ModelAdmin):
    list_display = ['product', 'transaction_type', 'reference_id', 'qty_in', 'qty_out', 'balance', 'transaction_date']
    list_filter = ['transaction_type']
    readonly_fields = ['created_at']
