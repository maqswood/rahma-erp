from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from apps.core.permissions import IsOwner, IsOwnerOrAccountant, BranchAccessMixin
from .models import Department, Employee, Attendance, Leave
from .serializers import DepartmentSerializer, EmployeeSerializer, AttendanceSerializer, LeaveSerializer

class DepartmentListCreateView(generics.ListCreateAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsOwnerOrAccountant]

class DepartmentDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsOwner]

class EmployeeListCreateView(BranchAccessMixin, generics.ListCreateAPIView):
    serializer_class = EmployeeSerializer
    search_fields = ['full_name','employee_code','national_id']
    filterset_fields = ['branch','department','status']

    def get_queryset(self):
        qs = Employee.objects.select_related('branch','department').all()
        return qs.filter(**self.get_branch_filter(self.request))

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsOwner()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class EmployeeDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Employee.objects.select_related('branch','department').all()
    serializer_class = EmployeeSerializer
    permission_classes = [IsOwnerOrAccountant]
    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user)

class AttendanceListCreateView(generics.ListCreateAPIView):
    queryset = Attendance.objects.select_related('employee').all()
    serializer_class = AttendanceSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['employee','attendance_date','is_present']

class AttendanceDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Attendance.objects.all()
    serializer_class = AttendanceSerializer
    permission_classes = [IsOwnerOrAccountant]

class LeaveListCreateView(generics.ListCreateAPIView):
    queryset = Leave.objects.select_related('employee').all()
    serializer_class = LeaveSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['employee','status','leave_type']
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class LeaveDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Leave.objects.all()
    serializer_class = LeaveSerializer
    permission_classes = [IsOwnerOrAccountant]
    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user)
