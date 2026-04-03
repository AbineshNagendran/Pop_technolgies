# apps/lockers/serializers.py

from rest_framework import serializers
from .models import Locker


class LockerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Locker
        fields = "__all__"
        read_only_fields = ["id", "status", "created_at", "updated_at"]

    def validate_capacity(self, value):
        if value <= 0:
            raise serializers.ValidationError("Capacity must be greater than 0.")
        return value

    def validate_price_per_day(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price per day must be greater than 0.")
        return value
