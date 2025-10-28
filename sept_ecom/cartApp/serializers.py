from rest_framework import serializers
from .models import Cart, CartItem
from productApp.models import Product

class CartItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.product_name', read_only=True)
    # product_id = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all(), source='product', write_only=True)
    # cart_id = serializers.PrimaryKeyRelatedField(queryset=Cart.objects.all(), source='cart', write_only=True)
    selling_price = serializers.DecimalField(source='product.selling_price', max_digits=10, decimal_places=2, read_only=True)
    subtotal = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = CartItem
        fields = [
            'id', 'product', 'product_name', 'selling_price', 'quantity', 'subtotal', 'added_at', 'updated_at'
        ]

class CartSerializer(serializers.ModelSerializer):
    user = serializers.CharField(source='user.email', read_only=True)
    items = CartItemSerializer(many=True, read_only=True)
    total_item = serializers.IntegerField(read_only=True)
    total_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = Cart
        fields = ['id', 'user', 'items', 'total_item', 'total_price', 'created_at', 'updated_at']
        
# class AddToCartSerializer(serializers.Serializer):
#     product_id = serializers.IntegerField()
#     quantity= serializers.IntegerField(min_value=1, default=1)
#     def validate_product_id(self, value):
#         try:
#             product=Product.objects.get(id=value, is_active= True)
#             if not product.stock:
#                 raise serializers.ValidationError("product is out of stock")
#             return value
#         except Product.DoesNotExist:
#             raise serializers.ValidationError("Product not found or inactive.")

# class UpdateCartItemSerializer(serializers.Serializer):
#     quantity = serializers.IntegerField(min_value=1)
#     def validate_quantity(self, value):
#         if value < 1:
#             raise serializers.ValidationError("Quantity must be at least 1.")
#         return value