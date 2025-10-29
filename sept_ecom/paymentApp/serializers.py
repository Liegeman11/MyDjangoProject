from rest_framework import serializers
from .models import Payment
from orderApp.models import Order

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            'id',
            'order',
            'amount',
            'payment_method',
            'status',
            'transaction_reference',
            'created_at'
        ]
        read_only_fields = ['created_at', 'status']


class MakePaymentSerializer(serializers.Serializer):
    order_id = serializers.IntegerField()
    payment_method = serializers.ChoiceField(
        choices=[
            ('card', 'Card'),
            ('bank_transfer', 'Bank Transfer'),
            ('wallet', 'Wallet'),
            ('cash_on_delivery', 'Cash on Delivery'),
        ]
    )

    def validate_order_id(self, value):
        try:
            order = Order.objects.get(id=value)
            if order.status == 'PAID':
                raise serializers.ValidationError("This order is already paid.")
            return value
        except Order.DoesNotExist:
            raise serializers.ValidationError("Order not found.")

