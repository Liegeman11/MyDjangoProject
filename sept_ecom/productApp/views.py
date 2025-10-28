# views 
# we'll use DRF viewers so we get list, create, retrieve, update, delete automatically.
from rest_framework import viewsets, permissions
from  .models import Product
from .serializers import ProductSerializer

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().order_by('-created_at')
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAdminUser]
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [permissions.AllowAny()]
        return [permissions.IsAdminUser()]

# from django.shortcuts import render

# # # Create your views here.
