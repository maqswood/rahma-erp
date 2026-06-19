from django.contrib import admin
from .models import ActivityLog

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'module', 'action', 'object_id', 'ip_address', 'created_at']
    list_filter = ['module', 'action']
    search_fields = ['user__username', 'module', 'action', 'object_id']
    readonly_fields = ['user', 'module', 'action', 'object_id', 'old_value', 'new_value', 'ip_address', 'created_at']

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
