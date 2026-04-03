from django.contrib.auth import authenticate
from rest_framework import serializers
from apps.user.models import User


class RegisterSerializer(serializers.ModelSerializer):
    role = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = ["username", "password", "role"]
        extra_kwargs = {"password": {"write_only": True}}

    def create(self, validated_data):
        validated_data["role"] = User._meta.get_field("role").default
        return User.objects.create_user(**validated_data)




class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(
            username=data.get('username'),
            password=data.get('password')
        )

        if user is None:
            raise serializers.ValidationError("Invalid credentials")

        return user
