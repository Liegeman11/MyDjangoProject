from rest_framework import serializers
from .models import Order, OrderItem, ShippingAddress

class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.product_name', read_only=True)

    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'product_name', 'quantity', 'price', 'subtotal']
        
class ShippingAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShippingAddress
        fields = '__all__'

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    total_items = serializers.IntegerField(read_only=True)
    shipping_address = ShippingAddressSerializer()

    class Meta:
        model = Order
        fields = ['id','order_number', 'user', 'items', 'total_price', 'total_items','shipping_address', 'status', 'created_at']
        read_only_fields = ['user', 'order_number', 'total_price', 'created_at']
        
    def create(self, validated_data):
        shipping_data =validated_data.pop('shipping_address')
        shipping_address = ShippingAddress.objects.create(**shipping_data)
        order= Order.objects.create(shipping_address=shipping_address, **validated_data)
        return order
