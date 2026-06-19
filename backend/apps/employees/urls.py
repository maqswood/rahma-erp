from django.urls import path
from .views import (DepartmentListCreateView,DepartmentDetailView,EmployeeListCreateView,
    EmployeeDetailView,AttendanceListCreateView,AttendanceDetailView,LeaveListCreateView,LeaveDetailView)
urlpatterns = [
    path('departments/', DepartmentListCreateView.as_view()),
    path('departments/<uuid:pk>/', DepartmentDetailView.as_view()),
    path('', EmployeeListCreateView.as_view()),
    path('<uuid:pk>/', EmployeeDetailView.as_view()),
    path('attendance/', AttendanceListCreateView.as_view()),
    path('attendance/<int:pk>/', AttendanceDetailView.as_view()),
    path('leaves/', LeaveListCreateView.as_view()),
    path('leaves/<uuid:pk>/', LeaveDetailView.as_view()),
]
