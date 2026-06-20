"""
AR Aging Report — computes how much each branch owes vs what has been collected,
bucketed into 0-30, 31-60, 61-90, 90+ day bands.

Logic:
  - Outstanding = SUM of delivered delivery total_amounts per branch
  - Collected   = SUM of cash_collections per branch
  - Net balance = Outstanding - Collected
  - Aging uses delivery_date to bucket the outstanding amount by days overdue
    relative to today.
"""
from datetime import date, timedelta
from decimal import Decimal
from django.db.models import Sum, Q
from apps.branches.models import Branch
from apps.operations.models import Delivery, CashCollection


BUCKETS = [
    ('current',   0,  30,  '0 – 30 days'),
    ('b31_60',   31,  60,  '31 – 60 days'),
    ('b61_90',   61,  90,  '61 – 90 days'),
    ('b91_plus', 91, None, '91+ days'),
]


def _days_old(delivery_date: date) -> int:
    return (date.today() - delivery_date).days


def get_ar_aging(branch_id=None, as_of: date = None) -> list[dict]:
    """
    Returns a list of dicts, one per branch, with aging buckets.
    Pass branch_id to filter to a single branch.
    Pass as_of to use a historical cut-off date (deliveries up to that date).
    """
    as_of = as_of or date.today()

    branch_qs = Branch.objects.filter(is_active=True)
    if branch_id:
        branch_qs = branch_qs.filter(pk=branch_id)

    results = []

    for branch in branch_qs.order_by('code'):
        # All delivered deliveries up to as_of
        deliveries = Delivery.objects.filter(
            branch=branch,
            status='delivered',
            delivery_date__lte=as_of,
        ).values('delivery_date', 'total_amount', 'delivery_number')

        # Total collected for this branch up to as_of
        collected = CashCollection.objects.filter(
            branch=branch,
            collection_date__lte=as_of,
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

        # Bucket deliveries
        buckets = {b[0]: Decimal('0') for b in BUCKETS}
        total_outstanding = Decimal('0')

        for d in deliveries:
            amt  = Decimal(str(d['total_amount']))
            days = (as_of - d['delivery_date']).days
            total_outstanding += amt
            for key, lo, hi, _ in BUCKETS:
                if hi is None:
                    if days >= lo:
                        buckets[key] += amt
                        break
                elif lo <= days <= hi:
                    buckets[key] += amt
                    break

        net_balance = total_outstanding - collected

        results.append({
            'branch_id':        str(branch.id),
            'branch_code':      branch.code,
            'branch_name':      branch.name,
            'total_delivered':  float(total_outstanding),
            'total_collected':  float(collected),
            'net_balance':      float(net_balance),
            'aging': {
                key: float(buckets[key]) for key, *_ in BUCKETS
            },
            'bucket_labels': {key: label for key, _, __, label in BUCKETS},
        })

    # Sort by net_balance descending (biggest debtors first)
    results.sort(key=lambda r: r['net_balance'], reverse=True)
    return results
