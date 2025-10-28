
# Create your models here.

from django.db import models
import uuid
from django.core.validators import MinValueValidator, MaxValueValidator

class Product(models.Model):
    product_name= models.CharField(max_length=255)
    description= models.TextField(max_length=225)
    created_at= models.DateTimeField(auto_now_add= True)
    updated_at =models.DateTimeField(auto_now= True)
    selling_price= models.DecimalField(max_digits=10, decimal_places=2)
    stock =models.PositiveIntegerField(default=0)
    cost_price= models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)], blank= True, null=  True)
    sku=models.CharField(max_length=100, unique= True)
    
    
    def save(self, *args, **kwargs):
        if not self.sku:
            self.sku= f" SKU-{uuid.uuid4().hex[:8].upper}"
        super().save(*args, **kwargs)
    
    @property
    def profit_margin(self):
        if self.cost_price:
            return ((self.selling_price - self.cost_price) / self.selling_price) * 100
        return 0
    
    def __str__(self):
        return self.product_name