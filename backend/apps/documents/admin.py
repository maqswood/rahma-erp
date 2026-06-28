from django.contrib import admin
from .models import Document

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ["title", "reference_type", "reference_id", "content_type", "created_at"]
    list_filter = ["reference_type", "content_type"]
    search_fields = ["title", "reference_id"]
