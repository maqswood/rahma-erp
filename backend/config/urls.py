from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/auth/', include('apps.users.urls')),
    path('api/v1/core/', include('apps.core.urls')),
    path('api/v1/branches/', include('apps.branches.urls')),
    path('api/v1/suppliers/', include('apps.suppliers.urls')),
    path('api/v1/products/', include('apps.products.urls')),
    path('api/v1/operations/', include('apps.operations.urls')),
    path('api/v1/accounting/', include('apps.accounting.urls')),
    path('api/v1/employees/', include('apps.employees.urls')),
    path('api/v1/payroll/', include('apps.payroll.urls')),
    path('api/v1/reports/', include('apps.reports.urls')),
    path('api/v1/dashboard/', include('apps.dashboard.urls')),
    path('api/v1/documents/', include('apps.documents.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
