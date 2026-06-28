from rest_framework import serializers
from .models import (
    Purchase, PurchaseItem, BranchRequest, BranchRequestItem,
    Delivery, DeliveryItem, DailyReport, ExpenseCategory, Expense, CashCollection
)

class PurchaseItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    class Meta:
        model = PurchaseItem
        exclude = ['purchase']

class PurchaseSerializer(serializers.ModelSerializer):
    items = PurchaseItemSerializer(many=True, read_only=True)
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    class Meta:
        model = Purchase
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by', 'updated_by', 'subtotal', 'total_amount']

class PurchaseWriteSerializer(serializers.ModelSerializer):
    items = PurchaseItemSerializer(many=True)
    class Meta:
        model = Purchase
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by', 'updated_by']

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        purchase = Purchase.objects.create(**validated_data)
        for item_data in items_data:
            PurchaseItem.objects.create(purchase=purchase, **item_data)
        purchase.recalculate_totals()
        return purchase

class BranchRequestItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    class Meta:
        model = BranchRequestItem
        exclude = ['request']

class BranchRequestSerializer(serializers.ModelSerializer):
    items = BranchRequestItemSerializer(many=True, read_only=True)
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    class Meta:
        model = BranchRequest
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by', 'updated_by']

class DeliveryItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    class Meta:
        model = DeliveryItem
        exclude = ['delivery']

class DeliverySerializer(serializers.ModelSerializer):
    items = DeliveryItemSerializer(many=True, read_only=True)
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    class Meta:
        model = Delivery
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by', 'updated_by', 'total_amount']

class DailyReportSerializer(serializers.ModelSerializer):
    total_sales = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    class Meta:
        model = DailyReport
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by', 'updated_by']

class ExpenseCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ExpenseCategory
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by', 'updated_by']

class ExpenseSerializer(serializers.ModelSerializer):
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    category_name = serializers.CharField(source='expense_category.name', read_only=True)
    class Meta:
        model = Expense
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by', 'updated_by']

class CashCollectionSerializer(serializers.ModelSerializer):
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    class Meta:
        model = CashCollection
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by', 'updated_by']

# ── External Sales ──────────────────────────────────────────────────────────
class ExternalCustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExternalCustomer
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by', 'updated_by']


class ExternalSaleItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    class Meta:
        model = ExternalSaleItem
        exclude = ['sale']


class ExternalSaleSerializer(serializers.ModelSerializer):
    items = ExternalSaleItemSerializer(many=True, read_only=True)
    customer_name = serializers.CharField(source='customer.name', read_only=True, default='Walk-in')
    class Meta:
        model = ExternalSale
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by', 'updated_by', 'total_amount']


class ExternalSaleWriteSerializer(serializers.ModelSerializer):
    items = ExternalSaleItemSerializer(many=True)
    class Meta:
        model = ExternalSale
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by', 'updated_by', 'total_amount']

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        sale = ExternalSale.objects.create(**validated_data)
        for item_data in items_data:
            ExternalSaleItem.objects.create(sale=sale, **item_data)
        sale.recalculate_totals()
        return sale


# ── Inventory Adjustments ────────────────────────────────────────────────────
class InventoryAdjustmentSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    class Meta:
        model = InventoryAdjustment
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by', 'updated_by']


# ── Supplier Payments ────────────────────────────────────────────────────────
class SupplierPaymentSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    purchase_number = serializers.CharField(source='purchase.purchase_number', read_only=True, default='')
    class Meta:
        model = SupplierPayment
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by', 'updated_by']


# ── Purchase Returns ──────────────────────────────────────────────────────────
class PurchaseReturnItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    class Meta:
        model = PurchaseReturnItem
        exclude = ['purchase_return']

class PurchaseReturnSerializer(serializers.ModelSerializer):
    items = PurchaseReturnItemSerializer(many=True, read_only=True)
    purchase_number = serializers.CharField(source='purchase.purchase_number', read_only=True)
    class Meta:
        model = PurchaseReturn
        fields = '__all__'
        read_only_fields = ['id','created_at','updated_at','created_by','updated_by','total_amount']

class PurchaseReturnWriteSerializer(serializers.ModelSerializer):
    items = PurchaseReturnItemSerializer(many=True)
    class Meta:
        model = PurchaseReturn
        fields = '__all__'
        read_only_fields = ['id','created_at','updated_at','created_by','updated_by','total_amount']

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        pr = PurchaseReturn.objects.create(**validated_data)
        for item in items_data:
            PurchaseReturnItem.objects.create(purchase_return=pr, **item)
        pr.recalculate_totals()
        return pr
