from django.contrib import admin
from .models import Branch

@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'manager_name', 'status']
    list_filter = ['status']
    search_fields = ['code', 'name']
