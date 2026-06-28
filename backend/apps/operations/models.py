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


# ── External Sales (Sales Van → External Customers) ─────────────────────────
from django.db import models
from apps.core.models import BaseModel
from apps.products.models import Product


class ExternalCustomer(BaseModel):
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)

    class Meta:
        db_table = 'external_customers'
        ordering = ['name']

    def __str__(self):
        return self.name


class ExternalSale(BaseModel):
    STATUS_CHOICES = [
        ('draft', 'Draft'), ('confirmed', 'Confirmed'), ('cancelled', 'Cancelled'),
    ]
    sale_number = models.CharField(max_length=50, unique=True)
    customer = models.ForeignKey(
        ExternalCustomer, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='sales'
    )
    sale_date = models.DateField()
    total_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='draft')
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'external_sales'
        ordering = ['-sale_date', '-created_at']

    def __str__(self):
        return self.sale_number

    def recalculate_totals(self):
        self.total_amount = sum(i.line_total for i in self.items.all())
        self.save(update_fields=['total_amount'])


class ExternalSaleItem(models.Model):
    sale = models.ForeignKey(ExternalSale, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=10, decimal_places=3)
    selling_price = models.DecimalField(max_digits=12, decimal_places=2)
    line_total = models.DecimalField(max_digits=14, decimal_places=2, default=0)

    class Meta:
        db_table = 'external_sale_items'

    def save(self, *args, **kwargs):
        self.line_total = self.quantity * self.selling_price
        super().save(*args, **kwargs)


# ── Inventory Adjustments ───────────────────────────────────────────────────

class InventoryAdjustment(BaseModel):
    REASON_CHOICES = [
        ('damage',    'Damage/Spoilage'),
        ('loss',      'Loss/Theft'),
        ('recount',   'Stock Recount'),
        ('return',    'Supplier Return'),
        ('other',     'Other'),
    ]
    adjustment_number = models.CharField(max_length=50, unique=True)
    adjustment_date = models.DateField()
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='adjustments')
    reason = models.CharField(max_length=20, choices=REASON_CHOICES)
    qty_before = models.DecimalField(max_digits=10, decimal_places=3)
    qty_after = models.DecimalField(max_digits=10, decimal_places=3)
    qty_change = models.DecimalField(max_digits=10, decimal_places=3)  # + or -
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'inventory_adjustments'
        ordering = ['-adjustment_date', '-created_at']

    def __str__(self):
        return self.adjustment_number


# ── Supplier Payments ───────────────────────────────────────────────────────

class SupplierPayment(BaseModel):
    PAYMENT_METHOD = [
        ('cash', 'Cash'), ('bank_transfer', 'Bank Transfer'), ('cheque', 'Cheque'),
    ]
    payment_number = models.CharField(max_length=50, unique=True)
    supplier = models.ForeignKey('suppliers.Supplier', on_delete=models.PROTECT, related_name='payments')
    purchase = models.ForeignKey(Purchase, null=True, blank=True, on_delete=models.SET_NULL, related_name='payments')
    payment_date = models.DateField()
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD, default='bank_transfer')
    reference = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'supplier_payments'
        ordering = ['-payment_date', '-created_at']

    def __str__(self):
        return self.payment_number


# ── Purchase Returns ─────────────────────────────────────────────────────────
class PurchaseReturn(BaseModel):
    STATUS_CHOICES = [('draft','Draft'),('approved','Approved'),('posted','Posted')]
    return_number = models.CharField(max_length=50, unique=True)
    purchase = models.ForeignKey(Purchase, on_delete=models.PROTECT, related_name='returns')
    return_date = models.DateField()
    reason = models.TextField()
    total_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft')

    class Meta:
        db_table = 'purchase_returns'
        ordering = ['-return_date', '-created_at']

    def __str__(self):
        return self.return_number

    def recalculate_totals(self):
        self.total_amount = sum(i.total_cost for i in self.items.all())
        self.save(update_fields=['total_amount'])


class PurchaseReturnItem(models.Model):
    purchase_return = models.ForeignKey(PurchaseReturn, on_delete=models.CASCADE, related_name='items')
    product  = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=10, decimal_places=3)
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2)
    total_cost = models.DecimalField(max_digits=14, decimal_places=2)

    class Meta:
        db_table = 'purchase_return_items'

    def save(self, *args, **kwargs):
        self.total_cost = self.quantity * self.unit_cost
        super().save(*args, **kwargs)
