from django.db import models
from apps.core.models import BaseModel
from apps.employees.models import Employee

class PayrollRun(BaseModel):
    STATUS_CHOICES = [('draft','Draft'),('approved','Approved'),('paid','Paid')]
    run_number = models.CharField(max_length=50, unique=True)
    period_month = models.PositiveIntegerField()  # 1-12
    period_year = models.PositiveIntegerField()
    total_amount = models.DecimalField(max_digits=16, decimal_places=2, default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft')
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'payroll_runs'
        unique_together = [['period_month', 'period_year']]
        ordering = ['-period_year','-period_month']

    def __str__(self):
        return f'{self.run_number} ({self.period_month}/{self.period_year})'

    def recalculate_total(self):
        self.total_amount = sum(s.net_salary for s in self.slips.all())
        self.save(update_fields=['total_amount'])

class PaySlip(models.Model):
    payroll_run = models.ForeignKey(PayrollRun, on_delete=models.CASCADE, related_name='slips')
    employee = models.ForeignKey(Employee, on_delete=models.PROTECT, related_name='payslips')
    basic_salary = models.DecimalField(max_digits=12, decimal_places=2)
    housing_allowance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    transport_allowance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    other_allowances = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    overtime_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    deductions = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    gross_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    net_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    is_paid = models.BooleanField(default=False)
    payment_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'payslips'
        unique_together = [['payroll_run', 'employee']]

    def save(self, *args, **kwargs):
        self.gross_salary = (self.basic_salary + self.housing_allowance +
                             self.transport_allowance + self.other_allowances + self.overtime_amount)
        self.net_salary = self.gross_salary - self.deductions
        super().save(*args, **kwargs)
