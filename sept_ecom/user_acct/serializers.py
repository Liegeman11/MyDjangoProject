from.models import CustomUser
from rest_framework import serializers


class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model= CustomUser
        fields= ["email", "full_name", "address", "phone_num", "password"]
        extra_kwargs= {"password": {"write_only":True}}

    def create(self, validated_data):
        user = CustomUser.objects.create_user(
            email= validated_data["email"],
            full_name= validated_data["full_name"],
            address= validated_data["address"],
            phone_num= validated_data["phone_num"],
            password= validated_data["password"]
        )
        return user
    
#     https://127.0.0.1:8000/api/user/register/

# What is this error and how to fix it