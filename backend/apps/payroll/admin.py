from django.contrib import admin
from .models import PayrollRun, PaySlip

class PaySlipInline(admin.TabularInline):
    model = PaySlip
    extra = 0
    readonly_fields = ['gross_salary', 'net_salary']

@admin.register(PayrollRun)
class PayrollRunAdmin(admin.ModelAdmin):
    list_display = ['run_number', 'period_month', 'period_year', 'total_amount', 'status']
    list_filter = ['status']
    inlines = [PaySlipInline]

@admin.register(PaySlip)
class PaySlipAdmin(admin.ModelAdmin):
    list_display = ['employee', 'payroll_run', 'net_salary', 'is_paid']
    list_filter = ['is_paid', 'payroll_run']
    readonly_fields = ['gross_salary', 'net_salary']
