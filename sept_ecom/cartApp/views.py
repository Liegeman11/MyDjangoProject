from django.shortcuts import get_object_or_404
from rest_framework.decorators import action
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from productApp.models import Product
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer


class cartViewSet(viewsets.ModelViewSet):
    queryset = Cart.objects.all()
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user)

    # ✅ Create Cart (only if not already exists)
    def create(self, request, *args, **kwargs):
        existing_cart = Cart.objects.filter(user=request.user).first()
        if existing_cart:
            serializer = self.get_serializer(existing_cart)
            return Response(
                {"message": "You already have an active cart.", "cart": serializer.data},
                status=status.HTTP_200_OK
            )

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response(
            {"message": "Cart created successfully.", "cart": serializer.data},
            status=status.HTTP_201_CREATED
        )

    # ✅ Add Item to Cart
    @action(detail=False, methods=['post'], url_path='add-item')
    def add_item(self, request):
        user = request.user
        product_id = request.data.get('product_id')
        quantity = int(request.data.get('quantity', 1))

        # Check input validity
        if not product_id:
            return Response({"error": "Product ID is required"}, status=status.HTTP_400_BAD_REQUEST)

        # Get product
        product = get_object_or_404(Product, id=product_id)
        if product.stock <= 0:
            return Response({"error": "This product is out of stock."}, status=status.HTTP_400_BAD_REQUEST)

        # Get or create cart
        cart, created = Cart.objects.get_or_create(user=user)

        # Get or create cart item
        cart_item, item_created = CartItem.objects.get_or_create(cart=cart, product=product)

        # Update quantity
        cart_item.quantity = cart_item.quantity + quantity if not item_created else quantity
        cart_item.save()

        serializer = CartSerializer(cart)

        return Response({
            "message": (
                "Cart created successfully and item added."
                if created else f"{quantity} x {product.product_name} added to cart."
            ),
            "cart": serializer.data
        }, status=status.HTTP_200_OK)


        
        # return Response({
        #     "message": f"{quantity} x {product.product_name} added to cart.",
        #     "cart_item": {
        #     "product": product.product_name,
        #     "quantity": item.quantity
        # }
        # }, status=status.HTTP_200_OK)
        

    # REMOVE ITEM
    @action(detail=False, methods=['post'], url_path='remove-item')
    def remove_item(self, request):
        user = request.user
        product_id = request.data.get('product_id')
        quantity = int(request.data.get('quantity', 1))

        if not product_id:
            return Response({"error": "Product ID is required"}, status=status.HTTP_400_BAD_REQUEST)

        cart = get_object_or_404(Cart, user=user)
        product = get_object_or_404(Product, id=product_id)
        cart_item = CartItem.objects.filter(cart=cart, product=product).first()

        if not cart_item:
            return Response({"error": "Item not found in cart"}, status=status.HTTP_404_NOT_FOUND)

        # Reduce quantity or remove the item
        if cart_item.quantity > quantity:
            cart_item.quantity -= quantity
            cart_item.save()
            message = f"Removed {quantity} x {product.product_name} from your cart."
        else:
            cart_item.delete()
            message = f"{product.product_name} removed completely from your cart."

        return Response({"message": message}, status=status.HTTP_200_OK)

    # CLEAR CART
    @action(detail=False, methods=['post'], url_path='clear-cart')
    def clear_cart(self, request):
        """Removes all items from the user's cart"""
        cart = get_object_or_404(Cart, user=request.user)
        cart.items.all().delete()
        return Response({"message": "Cart cleared successfully."}, status=status.HTTP_200_OK)

    #  CHECKOUT
    @action(detail=False, methods=['post'], url_path='checkout')
    def checkout(self, request):
        """Processes checkout and empties the cart"""
        cart = get_object_or_404(Cart, user=request.user)
        cart_items = cart.items.all()

        if not cart_items.exists():
            return Response({"error": "Your cart is empty."}, status=status.HTTP_400_BAD_REQUEST)

        total_price = 0
        for item in cart_items:
            if item.quantity > item.product.stock:
                return Response({
                    "error": f"Not enough stock for '{item.product.product_name}'. Available: {item.product.stock}."
                }, status=status.HTTP_400_BAD_REQUEST)

            # Deduct stock
            item.product.stock -= item.quantity
            item.product.save()

            total_price += item.quantity * item.product.selling_price

        # Clear the cart after checkout
        cart_items.delete()

        return Response({
            "message": "Checkout successful! Thank you for your purchase.",
            "total_amount": total_price
        }, status=status.HTTP_200_OK)

