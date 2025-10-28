# from rest_framework import serializers
# from .models import Product

# class ProductSerializer(serializers.ModelSerializer):
#     # profit_margin = serializers.SerializerMethodField()
#     class Meta:
#         model = Product
#         fields = ['id', 'product_name', 'description', 'selling_price','stock' ]
#         read_only_fields = [ 'cost_price','profit_margin', "sku"]
#     def get_profit_margin(self, obj):
#         return obj.profit_margin


from rest_framework import serializers
from .models import Product

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'product_name', 'description', 'selling_price', 'stock', 'cost_price', 'sku','created_at', 'updated_at','profit_margin']
        
        read_only_fields = ['sku','created_at', 'updated_at', 'profit_margin']
    def get_profit_margin(self, obj):
        return obj.profit_margin
    

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        request = self.context.get('request')
        if request and not request.user.is_staff:
            representation.pop('cost_price', None)
            representation.pop('profit_margin', None)
        return representation

    def validate(self, data):
        request = self.context.get('request')
        if request and not request.user.is_staff:
            data.pop('cost_price', None)
        return data
