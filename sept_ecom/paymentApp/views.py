from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.db import transaction
from .models import Payment
from orderApp.models import Order
from .serializers import PaymentSerializer, MakePaymentSerializer
import uuid


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all().order_by('-created_at')
    serializer_class = PaymentSerializer

    def get_queryset(self):
        """Return only the payments of the logged-in user."""
        user = self.request.user
        if user.is_staff:
            return Payment.objects.all().order_by('-created_at')
        return Payment.objects.filter(user=user).order_by('-created_at')

    # POST: /api/payment/make/
    @action(detail=False, methods=['post'], url_path='make')
    @transaction.atomic
    def make_payment(self, request):
        serializer = MakePaymentSerializer(data=request.data)
        if serializer.is_valid():
            order_id = serializer.validated_data['order_id']
            payment_method = serializer.validated_data['payment_method']

            try:
                order = Order.objects.select_for_update().get(id=order_id, user=request.user)
            except Order.DoesNotExist:
                return Response({"error": "Order not found."}, status=status.HTTP_404_NOT_FOUND)

            if order.status == 'PAID':
                return Response({"error": "This order is already paid."}, status=status.HTTP_400_BAD_REQUEST)

            # Create payment record
            transaction_reference = f"TXN-{uuid.uuid4().hex[:10].upper()}"
            payment = Payment.objects.create(
                user=request.user,
                order=order,
                payment_method=payment_method,
                transaction_reference=transaction_reference,
                amount=order.total_price,
                status='SUCCESS',
                paid_at=timezone.now()
            )

            # Update order status
            order.status = 'PAID'
            order.save()

            return Response(
                PaymentSerializer(payment).data,
                status=status.HTTP_201_CREATED
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # /api/payment/{id}/confirm/
    @action(detail=True, methods=['post'], url_path='confirm')
    def confirm_payment(self, request, pk=None):
        try:
            payment = Payment.objects.get(pk=pk, user=request.user)
        except Payment.DoesNotExist:
            return Response({"error": "Payment not found."}, status=status.HTTP_404_NOT_FOUND)

        if payment.status == 'SUCCESS':
            return Response({"message": "Payment already confirmed."}, status=status.HTTP_200_OK)

        payment.status = 'SUCCESS'
        payment.paid_at = timezone.now()
        payment.save()

        # Update related order
        payment.order.status = 'PAID'
        payment.order.save()

        return Response({"message": "Payment confirmed successfully."}, status=status.HTTP_200_OK)

    # /api/payment/{id}/refund/
    @action(detail=True, methods=['post'], url_path='refund')
    def refund_payment(self, request, pk=None):
        try:
            payment = Payment.objects.get(pk=pk, user=request.user)
        except Payment.DoesNotExist:
            return Response({"error": "Payment not found."}, status=status.HTTP_404_NOT_FOUND)

        if payment.status != 'SUCCESS':
            return Response({"error": "Only successful payments can be refunded."}, status=status.HTTP_400_BAD_REQUEST)

        # Update payment & order
        payment.status = 'REFUNDED'
        payment.refunded_at = timezone.now()
        payment.save()

        payment.order.status = 'REFUNDED'
        payment.order.save()

        return Response({"message": "Payment refunded successfully."}, status=status.HTTP_200_OK)
