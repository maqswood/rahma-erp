"""
Signals that fire on status transitions for all operational documents.
  - Inventory ledger update (Purchase posted, Delivery delivered)
  - Accounting journal posting
  - Email notification (async via Celery)
  - Low-stock alert after delivery
"""
from django.db.models.signals import pre_save
from django.dispatch import receiver
from .models import Purchase, Delivery, Expense


def _latest_balance(product_id):
    from .models import InventoryLedger
    entry = (InventoryLedger.objects
             .filter(product_id=product_id)
             .order_by('-transaction_date', '-id')
             .first())
    return entry.balance if entry else 0


def _fire_notification(doc_type, doc_number, new_status, user):
    try:
        from apps.core.tasks.email import notify_document_advanced
        name = user.full_name if user else 'System'
        notify_document_advanced.delay(doc_type, doc_number, new_status, name)
    except Exception:
        pass


@receiver(pre_save, sender=Purchase)
def purchase_status_changed(sender, instance, **kwargs):
    if not instance.pk:
        return
    try:
        old = Purchase.objects.get(pk=instance.pk)
    except Purchase.DoesNotExist:
        return

    if old.status == instance.status:
        return

    if instance.status == 'posted':
        from .models import InventoryLedger
        for item in instance.items.select_related('product').all():
            bal = _latest_balance(item.product_id)
            from decimal import Decimal
            from .wac import update_wac_on_purchase
            qty_in = Decimal(str(item.quantity))
            unit_cost = Decimal(str(item.unit_cost))
            new_wac = update_wac_on_purchase(item.product, qty_in, unit_cost)
            InventoryLedger.objects.create(
                product=item.product,
                transaction_type='purchase',
                reference_id=instance.purchase_number,
                qty_in=qty_in,
                qty_out=0,
                balance=bal + qty_in,
                unit_cost=new_wac,  # store WAC not just purchase price
                transaction_date=instance.purchase_date,
            )
        try:
            from apps.accounting.services import post_purchase_journal
            post_purchase_journal(instance, created_by=instance.updated_by)
        except Exception:
            pass

    _fire_notification('Purchase', instance.purchase_number, instance.status, instance.updated_by)


@receiver(pre_save, sender=Delivery)
def delivery_status_changed(sender, instance, **kwargs):
    if not instance.pk:
        return
    try:
        old = Delivery.objects.get(pk=instance.pk)
    except Delivery.DoesNotExist:
        return

    if old.status == instance.status:
        return

    if instance.status == 'delivered':
        from .models import InventoryLedger
        from apps.products.models import Product
        for item in instance.items.select_related('product').all():
            bal = _latest_balance(item.product_id)
            new_bal = max(bal - item.quantity, 0)
            InventoryLedger.objects.create(
                product=item.product,
                transaction_type='delivery',
                reference_id=instance.delivery_number,
                qty_in=0,
                qty_out=item.quantity,
                balance=new_bal,
                unit_cost=None,
                transaction_date=instance.delivery_date,
            )
            # Low-stock alert
            try:
                product = item.product
                if float(new_bal) <= float(product.minimum_stock):
                    from apps.core.tasks.email import notify_low_stock
                    notify_low_stock.delay(
                        product.name, product.product_code,
                        float(new_bal), float(product.minimum_stock)
                    )
            except Exception:
                pass

        try:
            from apps.accounting.services import post_delivery_journal
            post_delivery_journal(instance, created_by=instance.updated_by)
        except Exception:
            pass

    _fire_notification('Delivery', instance.delivery_number, instance.status, instance.updated_by)


@receiver(pre_save, sender=Expense)
def expense_status_changed(sender, instance, **kwargs):
    if not instance.pk:
        return
    try:
        old = Expense.objects.get(pk=instance.pk)
    except Expense.DoesNotExist:
        return

    if old.status == instance.status:
        return

    if instance.status == 'posted':
        try:
            from apps.accounting.services import post_expense_journal
            post_expense_journal(instance, created_by=instance.updated_by)
        except Exception:
            pass

    _fire_notification('Expense', instance.expense_number, instance.status, instance.updated_by)
