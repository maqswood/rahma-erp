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
