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

# ── New models ───────────────────────────────────────────────────────────────
from .models import ExternalCustomer, ExternalSale, ExternalSaleItem, InventoryAdjustment, SupplierPayment

@admin.register(ExternalCustomer)
class ExternalCustomerAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'is_active']
    search_fields = ['name', 'phone']

class ExternalSaleItemInline(admin.TabularInline):
    model = ExternalSaleItem
    extra = 1

@admin.register(ExternalSale)
class ExternalSaleAdmin(admin.ModelAdmin):
    list_display = ['sale_number', 'customer', 'sale_date', 'total_amount', 'status']
    list_filter = ['status']
    inlines = [ExternalSaleItemInline]

@admin.register(InventoryAdjustment)
class InventoryAdjustmentAdmin(admin.ModelAdmin):
    list_display = ['adjustment_number', 'product', 'adjustment_date', 'reason', 'qty_before', 'qty_change', 'qty_after']
    list_filter = ['reason']
    search_fields = ['adjustment_number']

@admin.register(SupplierPayment)
class SupplierPaymentAdmin(admin.ModelAdmin):
    list_display = ['payment_number', 'supplier', 'payment_date', 'amount', 'payment_method']
    list_filter = ['payment_method']
    search_fields = ['payment_number', 'reference']

from .models import PurchaseReturn, PurchaseReturnItem

class PurchaseReturnItemInline(admin.TabularInline):
    model = PurchaseReturnItem
    extra = 1

@admin.register(PurchaseReturn)
class PurchaseReturnAdmin(admin.ModelAdmin):
    list_display = ['return_number', 'purchase', 'return_date', 'total_amount', 'status']
    list_filter = ['status']
    inlines = [PurchaseReturnItemInline]
