# apps/reservations/serializers.py

from rest_framework import serializers

from apps.locker.models import Locker

from .models import Reservation


class ReservationSerializer(serializers.ModelSerializer):
    locker = serializers.PrimaryKeyRelatedField(queryset=Locker.objects.all())
    user = serializers.StringRelatedField(read_only=True)
    days = serializers.SerializerMethodField()
    location = serializers.CharField(source="locker.location", read_only=True)
    locker_number = serializers.CharField(source="locker.locker_number", read_only=True)

    class Meta:
        model = Reservation
        fields = [
            "id",
            "user",
            "locker",
            "locker_number",
            "location",
            "start_date",
            "end_date",
            "created_at",
            "days",
        ]
        read_only_fields = ["id", "user", "created_at", "days", "locker_number", "location"]

    def get_days(self, obj):
        return (obj.end_date - obj.start_date).days

    def validate(self, attrs):
        start_date = attrs.get("start_date")
        end_date = attrs.get("end_date")
        locker = attrs.get("locker")

        if start_date >= end_date:
            raise serializers.ValidationError("End date must be after start date.")

        overlapping_reservations = Reservation.objects.filter(
            locker=locker,
            start_date__lt=end_date,
            end_date__gt=start_date,
        )

        if self.instance is not None:
            overlapping_reservations = overlapping_reservations.exclude(pk=self.instance.pk)

        if overlapping_reservations.exists():
            raise serializers.ValidationError("This locker is already reserved for the selected dates.")

        return attrs
