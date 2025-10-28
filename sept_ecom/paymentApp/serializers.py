from rest_framework import serializers
from .models import Payment
from orderApp.models import Order

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['id', 'order', 'amount', 'method', 'status', 'reference', 'created_at']
        read_only_fields= ['created_at', 'status']
class MakePaymentSerializer(serializers.Serializer):
    order_id = serializers.IntegerField()
    method = serializers.ChoiceField(choices=[('TRANSFER', 'Bank Transfer'), ('CARD', 'Card'), ('CASH', 'Cash on Delivery')])

    def validate_order_id(self, value):
        try:
            order = Order.objects.get(id=value)
            if order.status == 'PAID':
                raise serializers.ValidationError("This order is already paid.")
            return value
        except Order.DoesNotExist:
            raise serializers.ValidationError("Order not found.")
