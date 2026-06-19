from rest_framework import serializers
from .models import Department, Employee, Attendance, Leave

class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = '__all__'
        read_only_fields = ['id','created_at','updated_at','created_by','updated_by']

class EmployeeSerializer(serializers.ModelSerializer):
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    department_name = serializers.CharField(source='department.name', read_only=True)
    total_salary = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    class Meta:
        model = Employee
        fields = '__all__'
        read_only_fields = ['id','created_at','updated_at','created_by','updated_by']

class AttendanceSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)
    class Meta:
        model = Attendance
        fields = '__all__'

class LeaveSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)
    class Meta:
        model = Leave
        fields = '__all__'
        read_only_fields = ['id','created_at','updated_at','created_by','updated_by']
