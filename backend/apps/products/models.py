from django.db import models
from apps.core.models import BaseModel

class Unit(BaseModel):
    name = models.CharField(max_length=50, unique=True)
    symbol = models.CharField(max_length=10)

    class Meta:
        db_table = 'units'
        ordering = ['name']

    def __str__(self):
        return self.symbol

class Category(BaseModel):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        db_table = 'categories'
        verbose_name_plural = 'categories'
        ordering = ['name']

    def __str__(self):
        return self.name

class Product(BaseModel):
    STATUS_CHOICES = [('active', 'Active'), ('inactive', 'Inactive')]
    product_code = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=255)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products')
    unit = models.ForeignKey(Unit, on_delete=models.PROTECT, related_name='products')
    minimum_stock = models.DecimalField(max_digits=10, decimal_places=3, default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')

    class Meta:
        db_table = 'products'
        ordering = ['name']

    def __str__(self):
        return f'{self.product_code} — {self.name}'
