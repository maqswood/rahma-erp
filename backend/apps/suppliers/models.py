from django.db import models
from apps.core.models import BaseModel

class Supplier(BaseModel):
    STATUS_CHOICES = [('active', 'Active'), ('inactive', 'Inactive')]
    supplier_code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=255)
    contact_person = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    vat_number = models.CharField(max_length=50, blank=True)
    address = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')

    class Meta:
        db_table = 'suppliers'
        ordering = ['name']

    def __str__(self):
        return f'{self.supplier_code} — {self.name}'
