from django.contrib import admin
from .models import Department, Employee, Attendance, Leave

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name']

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['employee_code', 'full_name', 'department', 'branch', 'job_title', 'status']
    list_filter = ['status', 'branch', 'department']
    search_fields = ['employee_code', 'full_name', 'national_id']

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['employee', 'attendance_date', 'is_present', 'check_in', 'check_out']
    list_filter = ['is_present']

@admin.register(Leave)
class LeaveAdmin(admin.ModelAdmin):
    list_display = ['employee', 'leave_type', 'start_date', 'end_date', 'days', 'status']
    list_filter = ['status', 'leave_type']
