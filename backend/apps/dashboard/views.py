from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import date, timedelta
from apps.operations.models import Purchase, Delivery, DailyReport, Expense, CashCollection
from apps.employees.models import Employee

class DashboardSummaryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        today = date.today()
        month_start = today.replace(day=1)

        # MTD sales from delivered deliveries
        mtd_sales = Delivery.objects.filter(
            status='delivered', delivery_date__gte=month_start
        ).aggregate(total=Sum('total_amount'))['total'] or 0

        # MTD purchases
        mtd_purchases = Purchase.objects.filter(
            purchase_date__gte=month_start
        ).aggregate(total=Sum('total_amount'))['total'] or 0

        # MTD expenses
        mtd_expenses = Expense.objects.filter(
            status='posted', expense_date__gte=month_start
        ).aggregate(total=Sum('amount'))['total'] or 0

        # MTD cash collections
        mtd_collections = CashCollection.objects.filter(
            collection_date__gte=month_start
        ).aggregate(total=Sum('amount'))['total'] or 0

        # Today's daily reports
        today_reports = DailyReport.objects.filter(report_date=today).aggregate(
            cash=Sum('cash_sales'), pos=Sum('pos_sales')
        )

        return Response({
            'period': {'month_start': month_start, 'today': today},
            'mtd': {
                'sales': mtd_sales,
                'purchases': mtd_purchases,
                'expenses': mtd_expenses,
                'cash_collections': mtd_collections,
                'net': mtd_sales - mtd_purchases - mtd_expenses,
            },
            'today': {
                'cash_sales': today_reports['cash'] or 0,
                'pos_sales': today_reports['pos'] or 0,
            },
            'counts': {
                'active_employees': Employee.objects.filter(status='active').count(),
            }
        })
