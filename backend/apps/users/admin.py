from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'full_name', 'role', 'branch', 'is_active']
    list_filter = ['role', 'is_active', 'branch']
    search_fields = ['username', 'full_name', 'email']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('ERP Info', {'fields': ('full_name', 'phone', 'role', 'branch')}),
    )
