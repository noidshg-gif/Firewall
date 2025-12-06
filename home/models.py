from django.db import models
from django.utils import timezone


class Store(models.Model):
    """Model për dyqanet"""
    name = models.CharField(max_length=100, unique=True)
    website = models.URLField()
    logo_url = models.URLField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']


class Product(models.Model):
    """Model për produktet"""
    name = models.CharField(max_length=500)
    description = models.TextField(blank=True, null=True)
    brand = models.CharField(max_length=100, blank=True, null=True)
    category = models.CharField(max_length=200, blank=True, null=True)
    image_url = models.URLField(blank=True, null=True)
    product_url = models.URLField()
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='products')
    sku = models.CharField(max_length=200, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['product_url', 'store']
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['name', 'brand']),
            models.Index(fields=['store', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.name} - {self.store.name}"


class Price(models.Model):
    """Model për çmimet dhe historikun"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='prices')
    price_euro = models.DecimalField(max_digits=10, decimal_places=2)
    price_lek = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    original_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    discount_percentage = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    is_available = models.BooleanField(default=True)
    recorded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-recorded_at']
        indexes = [
            models.Index(fields=['product', '-recorded_at']),
        ]
    
    def __str__(self):
        return f"{self.product.name} - {self.price_euro} € - {self.recorded_at.date()}"

