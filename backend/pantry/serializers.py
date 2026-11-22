from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import PantryItem, ShoppingListItem

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ("id", "username", "email", "password")

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class PantryItemSerializer(serializers.ModelSerializer):
    days_until_expiry = serializers.IntegerField(read_only=True)
    status = serializers.CharField(read_only=True)

    class Meta:
        model = PantryItem
        fields = (
            "id",
            "name",
            "quantity",
            "unit",
            "category",
            "location",
            "purchase_date",
            "expiration_date",
            "notes",
            "days_until_expiry",
            "status",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("created_at", "updated_at")

    def validate(self, attrs):
        purchase = attrs.get("purchase_date") or getattr(self.instance, "purchase_date", None)
        expiry = attrs.get("expiration_date") or getattr(self.instance, "expiration_date", None)
        if purchase and expiry and expiry < purchase:
            raise serializers.ValidationError(
                {"expiration_date": "Expiration date cannot be before the purchase date."}
            )
        return attrs


class ShoppingListItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShoppingListItem
        fields = ("id", "name", "quantity", "unit", "category", "checked", "created_at")
        read_only_fields = ("created_at",)
