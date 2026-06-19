from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.core.permissions import IsOwner, IsOwnerOrAccountant
from .models import PayrollRun, PaySlip
from .serializers import PayrollRunSerializer, PayrollRunCreateSerializer, PaySlipSerializer
from .services import generate_payroll_slips

class PayrollRunListCreateView(generics.ListCreateAPIView):
    queryset = PayrollRun.objects.prefetch_related('slips__employee').all()
    permission_classes = [IsOwnerOrAccountant]
    filterset_fields = ['status', 'period_year', 'period_month']

    def get_serializer_class(self):
        return PayrollRunCreateSerializer if self.request.method == 'POST' else PayrollRunSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class PayrollRunDetailView(generics.RetrieveUpdateAPIView):
    queryset = PayrollRun.objects.prefetch_related('slips__employee').all()
    serializer_class = PayrollRunSerializer
    permission_classes = [IsOwnerOrAccountant]

class GenerateSlipsView(APIView):
    permission_classes = [IsOwnerOrAccountant]

    def post(self, request, pk):
        try:
            run = PayrollRun.objects.get(pk=pk)
        except PayrollRun.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=404)
        if run.status != 'draft':
            return Response({'detail': 'Can only generate slips for draft payroll runs.'}, status=400)
        slips = generate_payroll_slips(run)
        return Response({'detail': f'{len(slips)} slips generated.'})

class PaySlipDetailView(generics.RetrieveUpdateAPIView):
    queryset = PaySlip.objects.select_related('employee','payroll_run').all()
    serializer_class = PaySlipSerializer
    permission_classes = [IsOwnerOrAccountant]
