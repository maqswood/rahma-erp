from django.db import models
from apps.core.models import BaseModel
from apps.branches.models import Branch

class Department(BaseModel):
    name = models.CharField(max_length=100, unique=True)
    class Meta:
        db_table = 'departments'
    def __str__(self):
        return self.name

class Employee(BaseModel):
    STATUS_CHOICES = [('active','Active'),('inactive','Inactive'),('on_leave','On Leave')]
    employee_code = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=255)
    national_id = models.CharField(max_length=20, unique=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name='employees')
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, related_name='employees')
    job_title = models.CharField(max_length=100)
    hire_date = models.DateField()
    base_salary = models.DecimalField(max_digits=12, decimal_places=2)
    housing_allowance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    transport_allowance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='active')

    class Meta:
        db_table = 'employees'
        ordering = ['full_name']

    def __str__(self):
        return f'{self.employee_code} — {self.full_name}'

    @property
    def total_salary(self):
        return self.base_salary + self.housing_allowance + self.transport_allowance

class Attendance(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='attendance')
    attendance_date = models.DateField()
    check_in = models.TimeField(null=True, blank=True)
    check_out = models.TimeField(null=True, blank=True)
    is_present = models.BooleanField(default=True)
    notes = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'attendance'
        unique_together = [['employee', 'attendance_date']]
        ordering = ['-attendance_date']

class Leave(BaseModel):
    LEAVE_TYPES = [('annual','Annual'),('sick','Sick'),('emergency','Emergency'),('unpaid','Unpaid')]
    STATUS_CHOICES = [('pending','Pending'),('approved','Approved'),('rejected','Rejected')]
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='leaves')
    leave_type = models.CharField(max_length=20, choices=LEAVE_TYPES)
    start_date = models.DateField()
    end_date = models.DateField()
    days = models.PositiveIntegerField()
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')

    class Meta:
        db_table = 'leaves'
        ordering = ['-start_date']
