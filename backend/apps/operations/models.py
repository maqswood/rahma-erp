from django.db import models
from django.db import transaction as db_transaction
from apps.core.models import BaseModel
from apps.branches.models import Branch
from apps.suppliers.models import Supplier
from apps.products.models import Product

STATUS_DRAFT = 'draft'
STATUS_SUBMITTED = 'submitted'
STATUS_APPROVED = 'approved'
STATUS_POSTED = 'posted'
STATUS_COMPLETED = 'completed'
STATUS_DELIVERED = 'delivered'

WORKFLOW_PURCHASE = [
    (STATUS_DRAFT, 'Draft'), (STATUS_SUBMITTED, 'Submitted'),
    (STATUS_APPROVED, 'Approved'), (STATUS_POSTED, 'Posted'),
]
WORKFLOW_REQUEST = [
    (STATUS_DRAFT, 'Draft'), (STATUS_SUBMITTED, 'Submitted'),
    (STATUS_APPROVED, 'Approved'), (STATUS_COMPLETED, 'Completed'),
]
WORKFLOW_DELIVERY = [
    (STATUS_DRAFT, 'Draft'), (STATUS_APPROVED, 'Approved'), (STATUS_DELIVERED, 'Delivered'),
]

# ── Purchases ────────────────────────────────────────────────────────────────
class Purchase(BaseModel):
    purchase_number = models.CharField(max_length=50, unique=True)
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name='purchases')
    purchase_date = models.DateField()
    invoice_number = models.CharField(max_length=100, blank=True)
    subtotal = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    status = models.CharField(max_length=15, choices=WORKFLOW_PURCHASE, default=STATUS_DRAFT)

    class Meta:
        db_table = 'purchases'
        ordering = ['-purchase_date', '-created_at']

    def __str__(self):
        return self.purchase_number

    def recalculate_totals(self):
        self.subtotal = sum(i.total_cost for i in self.items.all())
        self.total_amount = self.subtotal - self.discount
        self.save(update_fields=['subtotal', 'total_amount'])


class PurchaseItem(models.Model):
    purchase = models.ForeignKey(Purchase, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='purchase_items')
    quantity = models.DecimalField(max_digits=10, decimal_places=3)
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2)
    total_cost = models.DecimalField(max_digits=14, decimal_places=2)

    class Meta:
        db_table = 'purchase_items'

    def save(self, *args, **kwargs):
        self.total_cost = self.quantity * self.unit_cost
        super().save(*args, **kwargs)


# ── Branch Requests ──────────────────────────────────────────────────────────
class BranchRequest(BaseModel):
    request_number = models.CharField(max_length=50, unique=True)
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, related_name='requests')
    request_date = models.DateField()
    status = models.CharField(max_length=15, choices=WORKFLOW_REQUEST, default=STATUS_DRAFT)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'branch_requests'
        ordering = ['-request_date', '-created_at']

    def __str__(self):
        return self.request_number


class BranchRequestItem(models.Model):
    request = models.ForeignKey(BranchRequest, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    requested_qty = models.DecimalField(max_digits=10, decimal_places=3)

    class Meta:
        db_table = 'branch_request_items'


# ── Deliveries ───────────────────────────────────────────────────────────────
class Delivery(BaseModel):
    delivery_number = models.CharField(max_length=50, unique=True)
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, related_name='deliveries')
    request = models.ForeignKey(BranchRequest, null=True, blank=True, on_delete=models.SET_NULL)
    delivery_date = models.DateField()
    total_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    status = models.CharField(max_length=15, choices=WORKFLOW_DELIVERY, default=STATUS_DRAFT)

    class Meta:
        db_table = 'deliveries'
        ordering = ['-delivery_date', '-created_at']

    def __str__(self):
        return self.delivery_number

    def recalculate_totals(self):
        self.total_amount = sum(i.line_total for i in self.items.all())
        self.save(update_fields=['total_amount'])


class DeliveryItem(models.Model):
    delivery = models.ForeignKey(Delivery, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=10, decimal_places=3)
    selling_price = models.DecimalField(max_digits=12, decimal_places=2)
    line_total = models.DecimalField(max_digits=14, decimal_places=2)

    class Meta:
        db_table = 'delivery_items'

    def save(self, *args, **kwargs):
        self.line_total = self.quantity * self.selling_price
        super().save(*args, **kwargs)


# ── Inventory Ledger ─────────────────────────────────────────────────────────
class InventoryLedger(models.Model):
    TRANSACTION_TYPES = [
        ('purchase', 'Purchase'), ('delivery', 'Delivery'),
        ('adjustment', 'Adjustment'), ('return', 'Return'),
    ]
    id = models.AutoField(primary_key=True)
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='ledger_entries')
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    reference_id = models.CharField(max_length=100, blank=True)
    qty_in = models.DecimalField(max_digits=10, decimal_places=3, default=0)
    qty_out = models.DecimalField(max_digits=10, decimal_places=3, default=0)
    balance = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    transaction_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'inventory_ledger'
        ordering = ['-transaction_date', '-created_at']


# ── Branch Daily Reports ─────────────────────────────────────────────────────
class DailyReport(BaseModel):
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, related_name='daily_reports')
    report_date = models.DateField()
    cash_sales = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    pos_sales = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    expenses = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'daily_reports'
        unique_together = [['branch', 'report_date']]
        ordering = ['-report_date']

    @property
    def total_sales(self):
        return self.cash_sales + self.pos_sales


# ── Expense Categories & Expenses ────────────────────────────────────────────
class ExpenseCategory(BaseModel):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        db_table = 'expense_categories'
        verbose_name_plural = 'expense categories'

    def __str__(self):
        return self.name


class Expense(BaseModel):
    STATUS_CHOICES = [
        (STATUS_DRAFT, 'Draft'), (STATUS_SUBMITTED, 'Submitted'),
        (STATUS_APPROVED, 'Approved'), (STATUS_POSTED, 'Posted'),
    ]
    expense_number = models.CharField(max_length=50, unique=True)
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, related_name='expenses')
    expense_category = models.ForeignKey(ExpenseCategory, on_delete=models.PROTECT)
    expense_date = models.DateField()
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    description = models.TextField(blank=True)
    attachment = models.FileField(upload_to='expenses/', blank=True, null=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default=STATUS_DRAFT)

    class Meta:
        db_table = 'expenses'
        ordering = ['-expense_date', '-created_at']

    def __str__(self):
        return self.expense_number


# ── Cash Collections ─────────────────────────────────────────────────────────
class CashCollection(BaseModel):
    collection_number = models.CharField(max_length=50, unique=True)
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, related_name='cash_collections')
    collection_date = models.DateField()
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    collector_name = models.CharField(max_length=255)
    receipt_number = models.CharField(max_length=100, blank=True)

    class Meta:
        db_table = 'cash_collections'
        ordering = ['-collection_date', '-created_at']

    def __str__(self):
        return self.collection_number
