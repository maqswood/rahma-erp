from rest_framework import serializers
from .models import PayrollRun, PaySlip

class PaySlipSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)
    employee_code = serializers.CharField(source='employee.employee_code', read_only=True)
    class Meta:
        model = PaySlip
        fields = '__all__'

class PayrollRunSerializer(serializers.ModelSerializer):
    slips = PaySlipSerializer(many=True, read_only=True)
    class Meta:
        model = PayrollRun
        fields = '__all__'
        read_only_fields = ['id','created_at','updated_at','created_by','updated_by','total_amount']

class PayrollRunCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = PayrollRun
        fields = ['run_number','period_month','period_year','notes']
