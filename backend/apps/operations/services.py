"""Business-logic services for the operations module."""
from django.db import transaction as db_transaction


def auto_number(prefix: str, model, field: str) -> str:
    """Generate a sequential document number like PUR-00042."""
    from django.db.models import Max
    last = model.objects.aggregate(last=Max(field))['last']
    if last:
        try:
            n = int(str(last).split('-')[-1]) + 1
        except (ValueError, IndexError):
            n = 1
    else:
        n = 1
    return f"{prefix}-{n:05d}"


@db_transaction.atomic
def confirm_delivery(delivery, user=None):
    """Advance a delivery to delivered, update inventory, post journal."""
    from .models import InventoryLedger
    from apps.accounting.services import post_delivery_journal
    delivery.status = 'delivered'
    if user:
        delivery.updated_by = user
    delivery.save(update_fields=['status', 'updated_by'])
    post_delivery_journal(delivery, created_by=user)


@db_transaction.atomic
def post_purchase(purchase, user=None):
    """Advance a purchase to posted, update inventory, post journal."""
    from apps.accounting.services import post_purchase_journal
    purchase.status = 'posted'
    if user:
        purchase.updated_by = user
    purchase.save(update_fields=['status', 'updated_by'])
    post_purchase_journal(purchase, created_by=user)


@db_transaction.atomic
def post_expense(expense, user=None):
    """Advance expense to posted, post journal."""
    from apps.accounting.services import post_expense_journal
    expense.status = 'posted'
    if user:
        expense.updated_by = user
    expense.save(update_fields=['status', 'updated_by'])
    post_expense_journal(expense, created_by=user)
