from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from datetime import timedelta
from django.utils import timezone

from .models import Payment
from .serializers import PaymentSerializer
from orderApp.models import Order


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Payment.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'], url_path='make')
    def make_payment(self, request):
        """
        Create a payment for an existing order.
        """
        user = request.user
        order_id = request.data.get('order_id')
        payment_method = request.data.get('payment_method')

        if not order_id:
            return Response({"error": "Order ID is required."}, status=status.HTTP_400_BAD_REQUEST)
        if not payment_method:
            return Response({"error": "Payment method is required."}, status=status.HTTP_400_BAD_REQUEST)

        order = get_object_or_404(Order, id=order_id, user=user)

        if order.status.lower() == "paid":
            return Response({"error": "Order has already been paid for."}, status=status.HTTP_400_BAD_REQUEST)

        # Create the payment record
        payment = Payment.objects.create(
            user=user,
            order=order,
            amount=order.total_price,
            payment_method=payment_method,
            status="PENDING",
        )

        # Optionally update order status
        order.status = "PAID"
        order.save()

        serializer = PaymentSerializer(payment)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'], url_path='confirm')
    def confirm_payment(self, request, pk=None):
        """
        Confirm a payment (mark it as completed).
        """
        payment = get_object_or_404(self.get_queryset(), pk=pk)

        if payment.status == "COMPLETED":
            return Response({"error": "This payment is already confirmed."}, status=status.HTTP_400_BAD_REQUEST)

        payment.status = "COMPLETED"
        payment.confirmed_at = timezone.now()
        payment.save()

        # Update the related order
        payment.order.status = "PAID"
        payment.order.save()

        return Response({
            "message": "Payment confirmed successfully.",
            "payment": PaymentSerializer(payment).data
        }, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], url_path='refund')
    def refund_payment(self, request, pk=None):
        """
        Refund a completed payment (only within 7 days).
        """
        payment = get_object_or_404(self.get_queryset(), pk=pk)

        if payment.status != "COMPLETED":
            return Response({"error": "Only completed payments can be refunded."}, status=status.HTTP_400_BAD_REQUEST)

        # Refund allowed within 7 days
        if timezone.now() - payment.confirmed_at > timedelta(days=7):
            return Response({"error": "Refund period has expired (7 days)."}, status=status.HTTP_400_BAD_REQUEST)

        # Update statuses
        payment.status = "REFUNDED"
        payment.refunded_at = timezone.now()
        payment.save()

        order = payment.order
        order.status = "REFUNDED"
        order.save()

        return Response({
            "message": "Payment refunded successfully.",
            "payment": PaymentSerializer(payment).data
        }, status=status.HTTP_200_OK)
