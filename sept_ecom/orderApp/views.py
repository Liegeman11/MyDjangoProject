from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from productApp.models import Product
from .models import Order, OrderItem
from .serializers import OrderSerializer
from cartApp.models import Cart, CartItem


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    # ✅ FIXED: Properly handle create
    def create(self, request, *args, **kwargs):
        user = request.user
        shipping_address = request.data.get("shipping_address")  # ✅ capture it

        if not shipping_address:
            return Response(
                {"error": "Shipping address is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            cart = Cart.objects.get(user=user)
        except Cart.DoesNotExist:
            return Response(
                {"details": "Your cart is empty."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not cart.items.exists():
            return Response(
                {"details": "Your cart is empty."},
                status=status.HTTP_400_BAD_REQUEST
            )

        total_price = sum(item.subtotal for item in cart.items.all())

    # ✅ Save shipping_address to the order
        order = Order.objects.create(
            user=user,
            total_price=total_price,
            shipping_address=shipping_address,
            status="PENDING"
        )

        for item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.selling_price,
                subtotal=item.subtotal,
            )

    # Clear cart
        cart.items.all().delete()

        serializer = OrderSerializer(order)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


    # 🔄 Checkout action (alternative endpoint)
    @action(detail=False, methods=['post'], url_path='checkout')
    def checkout(self, request):
        user = request.user
        shipping_address = request.data.get("shipping_address")  # ✅ capture from frontend

        if not shipping_address:
            return Response(
                {"error": "Shipping address is required for checkout."},
                status=status.HTTP_400_BAD_REQUEST
            )

        cart = get_object_or_404(Cart, user=user)

        if not cart.items.exists():
            return Response(
                {"error": "Your cart is empty!"},
                status=status.HTTP_400_BAD_REQUEST
            )

        total_price = sum(item.subtotal for item in cart.items.all())

    # ✅ Save address
        order = Order.objects.create(
            user=user,
            total_price=total_price,
            shipping_address=shipping_address,
            status="PENDING"
        )

        for item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.selling_price,
                subtotal=item.subtotal
            )

        cart.items.all().delete()

        serializer = self.get_serializer(order)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


    # ✅ Confirm payment
    @action(detail=True, methods=['post'])
    def confirm_payment(self, request, pk=None):
        order = get_object_or_404(self.get_queryset(), pk=pk)

        if order.status == "COMPLETED":
            return Response(
                {"details": "Order already completed."},
                status=status.HTTP_400_BAD_REQUEST
            )

        for item in order.items.all():
            product = item.product
            if product.stock < item.quantity:
                return Response(
                    {"details": f"Not enough stock for {product.product_name}"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            product.stock -= item.quantity
            product.save()

        order.status = "COMPLETED"
        order.save()

        return Response(
            OrderSerializer(order).data,
            status=status.HTTP_200_OK
        )
