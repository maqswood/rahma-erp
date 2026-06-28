from apps.employees.models import Employee
from .models import PayrollRun, PaySlip

def generate_payroll_slips(payroll_run: PayrollRun):
    """Auto-generate payslips for all active employees."""
    employees = Employee.objects.filter(status='active')
    slips = []
    for emp in employees:
        slip, _ = PaySlip.objects.get_or_create(
            payroll_run=payroll_run,
            employee=emp,
            defaults={
                'basic_salary': emp.base_salary,
                'housing_allowance': emp.housing_allowance,
                'transport_allowance': emp.transport_allowance,
            }
        )
        slips.append(slip)
    payroll_run.recalculate_total()
    return slips


def mark_payroll_paid(payroll_run, user=None):
    """Mark payroll run as paid and post accounting journal."""
    from apps.accounting.services import post_payroll_journal
    payroll_run.status = 'paid'
    if user:
        payroll_run.updated_by = user
    payroll_run.save(update_fields=['status'])
    try:
        post_payroll_journal(payroll_run, created_by=user)
    except Exception:
        pass
