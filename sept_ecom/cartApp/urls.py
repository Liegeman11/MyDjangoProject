from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import cartViewSet

router = DefaultRouter()
router.register(r'cart', cartViewSet, basename='cart')

urlpatterns = [
    path('', include(router.urls)),
]

