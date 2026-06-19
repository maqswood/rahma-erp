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
