"""
Weighted Average Cost computation.

Formula per purchase posting:
  new_WAC = (old_balance * old_WAC + qty_in * purchase_unit_cost)
            / (old_balance + qty_in)

The WAC is stored on every InventoryLedger row so any point-in-time
valuation is available without recomputation.
"""
from decimal import Decimal, ROUND_HALF_UP
from .models import InventoryLedger


def compute_wac(product_id) -> Decimal:
    """Return the current weighted-average unit cost for a product."""
    last = (InventoryLedger.objects
            .filter(product_id=product_id, unit_cost__isnull=False)
            .order_by('-transaction_date', '-id')
            .first())
    return Decimal(str(last.unit_cost)) if last else Decimal('0')


def update_wac_on_purchase(product, qty_in: Decimal, purchase_unit_cost: Decimal) -> Decimal:
    """
    Compute and return the new WAC after a purchase receipt.
    Called during the purchase-posting signal.
    """
    last = (InventoryLedger.objects
            .filter(product=product)
            .order_by('-transaction_date', '-id')
            .first())

    old_balance = Decimal(str(last.balance))  if last else Decimal('0')
    old_wac     = Decimal(str(last.unit_cost)) if (last and last.unit_cost) else Decimal('0')

    if (old_balance + qty_in) == 0:
        return purchase_unit_cost

    new_wac = (
        (old_balance * old_wac + qty_in * purchase_unit_cost)
        / (old_balance + qty_in)
    ).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP)

    return new_wac


def get_inventory_valuation():
    """
    Returns list of {product_id, product_code, name, balance, wac, total_value}
    for all products with stock.
    """
    from apps.products.models import Product
    from django.db.models import OuterRef, Subquery

    latest_entry = (InventoryLedger.objects
                    .filter(product=OuterRef('pk'))
                    .order_by('-transaction_date', '-id'))

    products = (Product.objects
                .filter(is_active=True)
                .annotate(
                    current_balance=Subquery(latest_entry.values('balance')[:1]),
                    current_wac=Subquery(latest_entry.values('unit_cost')[:1]),
                ))

    result = []
    for p in products:
        bal = float(p.current_balance or 0)
        wac = float(p.current_wac or 0)
        result.append({
            'product_id':   str(p.id),
            'product_code': p.product_code,
            'name':         p.name,
            'balance':      bal,
            'wac':          wac,
            'total_value':  round(bal * wac, 2),
        })

    return sorted(result, key=lambda x: x['total_value'], reverse=True)
