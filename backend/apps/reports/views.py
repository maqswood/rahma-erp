from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, Count, Q
from django.utils.dateparse import parse_date
from apps.core.permissions import IsOwnerOrAccountant
from apps.operations.models import Purchase, Delivery, DailyReport, Expense, CashCollection
from apps.accounting.models import JournalEntry

class PurchaseReportView(APIView):
    permission_classes = [IsOwnerOrAccountant]

    def get(self, request):
        qs = Purchase.objects.all()
        date_from = request.query_params.get('date_from')
        date_to = request.query_params.get('date_to')
        supplier = request.query_params.get('supplier')
        if date_from:
            qs = qs.filter(purchase_date__gte=date_from)
        if date_to:
            qs = qs.filter(purchase_date__lte=date_to)
        if supplier:
            qs = qs.filter(supplier=supplier)
        summary = qs.aggregate(
            total_purchases=Sum('total_amount'),
            count=Count('id')
        )
        return Response({'filters': {'date_from': date_from, 'date_to': date_to, 'supplier': supplier}, 'summary': summary})

class SalesReportView(APIView):
    permission_classes = [IsOwnerOrAccountant]

    def get(self, request):
        qs = Delivery.objects.filter(status='delivered')
        date_from = request.query_params.get('date_from')
        date_to = request.query_params.get('date_to')
        branch = request.query_params.get('branch')
        if date_from:
            qs = qs.filter(delivery_date__gte=date_from)
        if date_to:
            qs = qs.filter(delivery_date__lte=date_to)
        if branch:
            qs = qs.filter(branch=branch)
        summary = qs.aggregate(total_sales=Sum('total_amount'), count=Count('id'))
        by_branch = qs.values('branch__name').annotate(total=Sum('total_amount')).order_by('-total')
        return Response({'summary': summary, 'by_branch': list(by_branch)})

class ExpenseReportView(APIView):
    permission_classes = [IsOwnerOrAccountant]

    def get(self, request):
        qs = Expense.objects.filter(status='posted')
        date_from = request.query_params.get('date_from')
        date_to = request.query_params.get('date_to')
        branch = request.query_params.get('branch')
        if date_from:
            qs = qs.filter(expense_date__gte=date_from)
        if date_to:
            qs = qs.filter(expense_date__lte=date_to)
        if branch:
            qs = qs.filter(branch=branch)
        summary = qs.aggregate(total_expenses=Sum('amount'), count=Count('id'))
        by_category = qs.values('expense_category__name').annotate(total=Sum('amount')).order_by('-total')
        return Response({'summary': summary, 'by_category': list(by_category)})

class CashFlowReportView(APIView):
    permission_classes = [IsOwnerOrAccountant]

    def get(self, request):
        date_from = request.query_params.get('date_from')
        date_to = request.query_params.get('date_to')
        branch = request.query_params.get('branch')

        collections_qs = CashCollection.objects.all()
        expenses_qs = Expense.objects.filter(status='posted')

        if date_from:
            collections_qs = collections_qs.filter(collection_date__gte=date_from)
            expenses_qs = expenses_qs.filter(expense_date__gte=date_from)
        if date_to:
            collections_qs = collections_qs.filter(collection_date__lte=date_to)
            expenses_qs = expenses_qs.filter(expense_date__lte=date_to)
        if branch:
            collections_qs = collections_qs.filter(branch=branch)
            expenses_qs = expenses_qs.filter(branch=branch)

        total_in = collections_qs.aggregate(total=Sum('amount'))['total'] or 0
        total_out = expenses_qs.aggregate(total=Sum('amount'))['total'] or 0
        return Response({'total_cash_in': total_in, 'total_cash_out': total_out, 'net': total_in - total_out})

class BranchPerformanceReportView(APIView):
    permission_classes = [IsOwnerOrAccountant]

    def get(self, request):
        date_from = request.query_params.get('date_from')
        date_to = request.query_params.get('date_to')
        qs = DailyReport.objects.all()
        if date_from:
            qs = qs.filter(report_date__gte=date_from)
        if date_to:
            qs = qs.filter(report_date__lte=date_to)
        by_branch = qs.values('branch__name').annotate(
            total_cash=Sum('cash_sales'),
            total_pos=Sum('pos_sales'),
            total_expenses=Sum('expenses'),
        ).order_by('-total_cash')
        return Response({'by_branch': list(by_branch)})


class ARAgingReportView(APIView):
    permission_classes = [IsOwnerOrAccountant]

    def get(self, request):
        from datetime import date as _date
        from .aging import get_ar_aging
        branch_id = request.query_params.get('branch')
        as_of_str = request.query_params.get('as_of')
        as_of = None
        if as_of_str:
            try:
                from datetime import datetime
                as_of = datetime.strptime(as_of_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        data = get_ar_aging(branch_id=branch_id, as_of=as_of)
        return Response({'as_of': str(as_of or _date.today()), 'branches': data})


class ARAgingPDFView(APIView):
    permission_classes = [IsOwnerOrAccountant]

    def get(self, request):
        from datetime import date as _date, datetime
        from django.http import HttpResponse
        from .aging import get_ar_aging
        from apps.core.pdf.ar_aging import generate_ar_aging_pdf

        branch_id = request.query_params.get('branch')
        as_of_str = request.query_params.get('as_of')
        as_of = None
        if as_of_str:
            try:
                as_of = datetime.strptime(as_of_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        as_of = as_of or _date.today()
        data = get_ar_aging(branch_id=branch_id, as_of=as_of)
        pdf_bytes = generate_ar_aging_pdf(data, as_of=as_of)
        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="ar_aging_{as_of}.pdf"'
        return response


class BranchProfitabilityView(APIView):
    """
    Branch Profit = Sales (daily reports) - Product Cost (deliveries) - Expenses
    GET /api/v1/reports/branch-profitability/?date_from=&date_to=
    """
    permission_classes = [IsOwnerOrAccountant]

    def get(self, request):
        from django.db.models import Sum
        from apps.operations.models import DailyReport, Delivery, Expense
        from apps.branches.models import Branch

        date_from = request.query_params.get('date_from')
        date_to   = request.query_params.get('date_to')

        branches = Branch.objects.filter(is_active=True)
        results = []
        grand_profit = 0

        for branch in branches.order_by('code'):
            # Sales from daily reports
            dr_qs = DailyReport.objects.filter(branch=branch)
            if date_from: dr_qs = dr_qs.filter(report_date__gte=date_from)
            if date_to:   dr_qs = dr_qs.filter(report_date__lte=date_to)
            sales_agg = dr_qs.aggregate(
                cash=Sum('cash_sales'), pos=Sum('pos_sales')
            )
            total_sales = float(sales_agg['cash'] or 0) + float(sales_agg['pos'] or 0)

            # Product cost from delivered deliveries
            del_qs = Delivery.objects.filter(branch=branch, status='delivered')
            if date_from: del_qs = del_qs.filter(delivery_date__gte=date_from)
            if date_to:   del_qs = del_qs.filter(delivery_date__lte=date_to)
            product_cost = float(del_qs.aggregate(t=Sum('total_amount'))['t'] or 0)

            # Expenses
            exp_qs = Expense.objects.filter(branch=branch, status='posted')
            if date_from: exp_qs = exp_qs.filter(expense_date__gte=date_from)
            if date_to:   exp_qs = exp_qs.filter(expense_date__lte=date_to)
            total_expenses = float(exp_qs.aggregate(t=Sum('amount'))['t'] or 0)

            net_profit = total_sales - product_cost - total_expenses
            grand_profit += net_profit

            results.append({
                'branch_id':     str(branch.id),
                'branch_code':   branch.code,
                'branch_name':   branch.name,
                'total_sales':   total_sales,
                'product_cost':  product_cost,
                'total_expenses': total_expenses,
                'net_profit':    net_profit,
                'margin_pct':    round((net_profit / total_sales * 100), 2) if total_sales else 0,
            })

        results.sort(key=lambda r: r['net_profit'], reverse=True)
        return Response({
            'date_from': date_from, 'date_to': date_to,
            'branches': results,
            'grand_profit': grand_profit,
        })


class SalesVanProfitabilityView(APIView):
    """
    Sales Van Profit = Deliveries Revenue + External Sales - Purchase Cost - SV Expenses
    GET /api/v1/reports/sales-van-profitability/?date_from=&date_to=
    """
    permission_classes = [IsOwnerOrAccountant]

    def get(self, request):
        from django.db.models import Sum
        from apps.operations.models import Delivery, Purchase, Expense, ExternalSale

        date_from = request.query_params.get('date_from')
        date_to   = request.query_params.get('date_to')

        def filt_date(qs, date_field):
            if date_from: qs = qs.filter(**{f'{date_field}__gte': date_from})
            if date_to:   qs = qs.filter(**{f'{date_field}__lte': date_to})
            return qs

        # Internal delivery revenue (what branches were charged)
        del_rev = float(filt_date(Delivery.objects.filter(status='delivered'), 'delivery_date')
                        .aggregate(t=Sum('total_amount'))['t'] or 0)

        # External sales revenue
        ext_rev = float(filt_date(ExternalSale.objects.filter(status='confirmed'), 'sale_date')
                        .aggregate(t=Sum('total_amount'))['t'] or 0)

        # Purchase cost
        pur_cost = float(filt_date(Purchase.objects.filter(status='posted'), 'purchase_date')
                         .aggregate(t=Sum('total_amount'))['t'] or 0)

        # Sales Van expenses (no specific branch filter — all non-branch expenses)
        exp_cost = float(filt_date(Expense.objects.filter(status='posted'), 'expense_date')
                         .aggregate(t=Sum('amount'))['t'] or 0)

        net_profit = del_rev + ext_rev - pur_cost - exp_cost

        return Response({
            'date_from': date_from, 'date_to': date_to,
            'delivery_revenue':  del_rev,
            'external_sales':    ext_rev,
            'total_revenue':     del_rev + ext_rev,
            'purchase_cost':     pur_cost,
            'operating_expenses': exp_cost,
            'net_profit':        net_profit,
        })


class ConsolidatedProfitView(APIView):
    """
    Group Profit = Branch Profits + Sales Van Profit - Head Office Expenses
    GET /api/v1/reports/consolidated-profit/?date_from=&date_to=
    """
    permission_classes = [IsOwnerOrAccountant]

    def get(self, request):
        import requests as req_lib
        from django.test import RequestFactory
        from rest_framework.request import Request

        date_from = request.query_params.get('date_from')
        date_to   = request.query_params.get('date_to')
        params = {}
        if date_from: params['date_from'] = date_from
        if date_to:   params['date_to']   = date_to

        # Reuse existing views
        bp_view = BranchProfitabilityView()
        sv_view = SalesVanProfitabilityView()

        bp_resp = bp_view.get(request)
        sv_resp = sv_view.get(request)

        branch_profits = bp_resp.data['grand_profit']
        sv_profit = sv_resp.data['net_profit']
        group_profit = branch_profits + sv_profit

        return Response({
            'date_from': date_from, 'date_to': date_to,
            'branch_profits':  branch_profits,
            'sales_van_profit': sv_profit,
            'group_net_profit': group_profit,
            'branch_detail': bp_resp.data['branches'],
            'sales_van_detail': sv_resp.data,
        })


class TopProductsView(APIView):
    """Top products by delivery quantity/value. GET /api/v1/reports/top-products/"""
    permission_classes = [IsOwnerOrAccountant]

    def get(self, request):
        from django.db.models import Sum, Count
        from apps.operations.models import DeliveryItem
        date_from = request.query_params.get('date_from')
        date_to   = request.query_params.get('date_to')
        limit = int(request.query_params.get('limit', 10))

        qs = DeliveryItem.objects.filter(delivery__status='delivered')
        if date_from: qs = qs.filter(delivery__delivery_date__gte=date_from)
        if date_to:   qs = qs.filter(delivery__delivery_date__lte=date_to)

        top = (qs.values('product__product_code', 'product__name')
                 .annotate(total_qty=Sum('quantity'), total_value=Sum('line_total'), orders=Count('id'))
                 .order_by('-total_value')[:limit])

        return Response({'top_products': list(top)})


class TopSuppliersView(APIView):
    """Top suppliers by purchase value. GET /api/v1/reports/top-suppliers/"""
    permission_classes = [IsOwnerOrAccountant]

    def get(self, request):
        from django.db.models import Sum, Count
        from apps.operations.models import Purchase
        date_from = request.query_params.get('date_from')
        date_to   = request.query_params.get('date_to')
        limit = int(request.query_params.get('limit', 10))

        qs = Purchase.objects.filter(status='posted')
        if date_from: qs = qs.filter(purchase_date__gte=date_from)
        if date_to:   qs = qs.filter(purchase_date__lte=date_to)

        top = (qs.values('supplier__supplier_code', 'supplier__name')
                 .annotate(total_value=Sum('total_amount'), orders=Count('id'))
                 .order_by('-total_value')[:limit])

        return Response({'top_suppliers': list(top)})


class InventorySummaryReportView(APIView):
    """Monthly stock summary per product. GET /api/v1/reports/inventory-summary/"""
    permission_classes = [IsOwnerOrAccountant]

    def get(self, request):
        from django.db.models import Sum
        from apps.operations.models import InventoryLedger
        from apps.products.models import Product
        from django.db.models import OuterRef, Subquery

        date_from = request.query_params.get('date_from')
        date_to   = request.query_params.get('date_to')

        qs = InventoryLedger.objects.all()
        if date_from: qs = qs.filter(transaction_date__gte=date_from)
        if date_to:   qs = qs.filter(transaction_date__lte=date_to)

        summary = (qs.values('product__product_code', 'product__name')
                     .annotate(
                         total_in=Sum('qty_in'),
                         total_out=Sum('qty_out'),
                     ).order_by('product__product_code'))

        # Get current balance for each
        latest_bal = (InventoryLedger.objects
                      .filter(product=OuterRef('pk'))
                      .order_by('-transaction_date', '-id')
                      .values('balance')[:1])
        products = Product.objects.filter(is_active=True).annotate(
            current_balance=Subquery(latest_bal)
        ).values('product_code', 'name', 'minimum_stock', 'current_balance')

        return Response({
            'date_from': date_from, 'date_to': date_to,
            'movements': list(summary),
            'current_stock': list(products),
        })
