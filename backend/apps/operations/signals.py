"""
Django signals that auto-update the InventoryLedger when:
  - A Purchase is posted  → stock IN
  - A Delivery is delivered → stock OUT
"""
from django.db.models.signals import pre_save
from django.dispatch import receiver
from .models import Purchase, Delivery, InventoryLedger


def _get_latest_balance(product_id):
    entry = InventoryLedger.objects.filter(product_id=product_id).order_by('-transaction_date', '-id').first()
    return entry.balance if entry else 0


@receiver(pre_save, sender=Purchase)
def purchase_posted_handler(sender, instance, **kwargs):
    if not instance.pk:
        return
    try:
        old = Purchase.objects.get(pk=instance.pk)
    except Purchase.DoesNotExist:
        return
    if old.status != 'posted' and instance.status == 'posted':
        for item in instance.items.select_related('product').all():
            bal = _get_latest_balance(item.product_id)
            InventoryLedger.objects.create(
                product=item.product,
                transaction_type='purchase',
                reference_id=instance.purchase_number,
                qty_in=item.quantity,
                qty_out=0,
                balance=bal + item.quantity,
                unit_cost=item.unit_cost,
                transaction_date=instance.purchase_date,
            )


@receiver(pre_save, sender=Delivery)
def delivery_delivered_handler(sender, instance, **kwargs):
    if not instance.pk:
        return
    try:
        old = Delivery.objects.get(pk=instance.pk)
    except Delivery.DoesNotExist:
        return
    if old.status != 'delivered' and instance.status == 'delivered':
        for item in instance.items.select_related('product').all():
            bal = _get_latest_balance(item.product_id)
            InventoryLedger.objects.create(
                product=item.product,
                transaction_type='delivery',
                reference_id=instance.delivery_number,
                qty_in=0,
                qty_out=item.quantity,
                balance=max(bal - item.quantity, 0),
                unit_cost=None,
                transaction_date=instance.delivery_date,
            )
