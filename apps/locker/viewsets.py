from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.reservations.models import Reservation
from apps.user.permissions import IsAdmin

from .models import Locker
from .serializers import LockerSerializer


class LockerViewSet(viewsets.ModelViewSet):
    queryset = Locker.objects.all().order_by("locker_number")
    serializer_class = LockerSerializer

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            permission_classes = [IsAuthenticated, IsAdmin]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]

    def list(self, request, *args, **kwargs):
        serializer = self.get_serializer(self.get_queryset(), many=True)
        return Response(
            {
                "message": "Locker list fetched",
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        locker = serializer.save()
        return Response(
            {
                "message": "Locker created successfully",
                "data": self.get_serializer(locker).data,
            },
            status=status.HTTP_201_CREATED,
        )

    def retrieve(self, request, *args, **kwargs):
        serializer = self.get_serializer(self.get_object())
        return Response({"data": serializer.data}, status=status.HTTP_200_OK)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        locker = serializer.save()
        return Response(
            {
                "message": "Locker updated successfully",
                "data": self.get_serializer(locker).data,
            },
            status=status.HTTP_200_OK,
        )

    def destroy(self, request, *args, **kwargs):
        locker = self.get_object()

        if Reservation.objects.filter(locker=locker).exists():
            return Response(
                {"error": "Locker has reservations and cannot be deleted"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        locker.delete()
        return Response(
            {"message": "Locker deleted successfully"},
            status=status.HTTP_200_OK,
        )
