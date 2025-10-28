# from django.shortcuts import render

# # Create your views here.


from django.shortcuts import render
from django.http import HttpResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework import status
from .serializers import RegisterSerializer
from rest_framework.response import Response
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from .models import CustomUser
from django.views.decorators.csrf import csrf_exempt
from rest_framework.exceptions import AuthenticationFailed, ValidationError
from rest_framework.permissions import IsAuthenticated

@api_view(["POST"])
def register_user(request):
    serializer= RegisterSerializer(data = request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "User created successfully"}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@csrf_exempt
@api_view(['POST'])

def login_page(request):
    email =request.data.get('email')
    password = request.data.get('password')
    
    user= authenticate(email=email, password=password)
    if user:
        refresh= RefreshToken.for_user(user)
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        })
    return Response({'detail': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def user_profile(request):
    user= request.data
    if not user:
        return Response({
            "details": "Enter the correct information"
        })
    return Response({
        "email":user.email,
        "full_name": user.full_name
    })
    

@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def update_profile(request):
    user = request.user
    user.email = request.data.get("email", user.email)
    user.address = request.data.get("address", user.address)

    user.save()
    return Response({
            "details": "Profile updated successfully"
        })
@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def change_password(request):
    user = request.user
    current_password = request.data.get("current_password")
    recent_password = request.data.get("recent_password")
    if not user.check_password(current_password):
        return Response({"Details": "the password you entered is not correct"})
    user.set_password(recent_password)
    user.save()
    return Response({"Details": "password change successfully"})
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_view(request):
    try:
        refresh_token=request.data['refresh']
        token = RefreshToken(refresh_token)
        token.blacklist()
        return Response({"detail": "Successfully logged out"}, status=status.HTTP_200_OK)
    except Exception:
        raise ValidationError("Invalid refresh token")










# @permission_classes
# def landing_page(request):
#     return HttpResponse("welcome to class")

