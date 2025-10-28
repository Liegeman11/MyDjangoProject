from django.db import models
from django.conf import settings
from decimal import Decimal
from datetime import datetime
from cartApp.models import Cart, CartItem
from productApp.models import Product

User = settings.AUTH_USER_MODEL

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    order_number = models.CharField(max_length=50, unique=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_items = models.PositiveIntegerField(default=0)
    # shipping_address = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order {self.order_number} by {self.user.email}"

    @property
    def total_items(self):
        return sum(item.quantity for item in self.items.all())

    def save(self, *args, **kwargs):
        # ✅ Auto-generate unique order number before saving
        if not self.order_number:
            today = datetime.now().strftime('%Y%m%d')  # e.g. 20251006
            count_today = Order.objects.filter(
                created_at__date=datetime.now().date()
            ).count() + 1
            self.order_number = f"ORD-{today}-{count_today:03d}"
        super().save(*args, **kwargs)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity} x {self.product.product_name}"

    def save(self, *args, **kwargs):
        self.subtotal = self.quantity * self.price
        super().save(*args, **kwargs)

class ShippingAddress(models.Model):
    order = models.OneToOneField(Order, related_name= 'shipping_address', on_delete=models.CASCADE,)
    address= models.CharField(max_length=225)
    city= models.CharField(max_length=100)
    state= models.CharField(max_length=100)
    postal_code= models.CharField(max_length=20)
    country= models.CharField(max_length=100)
    
    def __str__(self):
        return f"{self.address}, {self.city}"
