"""
URL configuration for sept_ecom project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.conf import settings
from django.views.generic import TemplateView
from . import views as vw


urlpatterns = [
    path("admin/", admin.site.urls),
    path('', TemplateView.as_view(template_name= 'index.html'), name="index"),
    path("api/user/", include("user_acct.urls")),
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"), #login
    path("api/token/refresh", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/products/", include("productApp.urls")),
    path("api-auth/", include("rest_framework.urls")), # for authetication in the browser 
    path('api/', include('cartApp.urls')),
    path('api/', include('orderApp.urls')),
    path('api/', include('paymentApp.urls')),
    path('form_page/', vw.contact_page, name='form_page')


]
# urlpatterns = [
#     path("admin/", admin.site.urls),
#     path("", vs. landing_page, name="home")
# ]
