from apps.core.models import BaseModel
from django.db import models


class Branch(BaseModel):
    STATUS_CHOICES = [('active', 'Active'), ('inactive', 'Inactive')]

    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=255)
    manager_name = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    opening_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')

    class Meta:
        db_table = 'branches'
        ordering = ['code']

    def __str__(self):
        return f'{self.code} — {self.name}'
