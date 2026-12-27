from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Item

User = get_user_model()


class ItemSerializer(serializers.ModelSerializer):
    owner_username = serializers.CharField(source="owner.username", read_only=True)
    auth_type_display = serializers.CharField(source="get_auth_type_display", read_only=True)

    class Meta:
        model = Item
        fields = [
            "id",
            "title",
            "description",
            "auth_type",
            "auth_type_display",
            "owner_username",
            "created_at",
        ]
        read_only_fields = ["id", "auth_type", "auth_type_display", "owner_username", "created_at"]


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=4)

    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]
        read_only_fields = ["id"]

    def create(self, validated_data):
        return User.objects.create_user(
            username=validated_data["username"],
            email=validated_data.get("email", ""),
            password=validated_data["password"],
        )
