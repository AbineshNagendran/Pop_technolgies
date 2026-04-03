from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Reservation
from .serializers import ReservationSerializer


class ReservationViewSet(viewsets.ModelViewSet):
    serializer_class = ReservationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Reservation.objects.select_related("user", "locker").order_by("-created_at")
        if self.request.user.role == "admin":
            return queryset
        return queryset.filter(user=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        reservation = serializer.save(user=request.user)

        locker = reservation.locker
        locker.status = "reserved"
        locker.save(update_fields=["status", "updated_at"])

        return Response(
            {
                "message": "Locker reserved",
                "data": self.get_serializer(reservation).data,
            },
            status=status.HTTP_201_CREATED,
        )

    def list(self, request, *args, **kwargs):
        serializer = self.get_serializer(self.get_queryset(), many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def retrieve(self, request, *args, **kwargs):
        serializer = self.get_serializer(self.get_object())
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["put"], url_path="release")
    def release(self, request, pk=None):
        reservation = self.get_object()
        locker = reservation.locker
        reservation.delete()

        if not Reservation.objects.filter(locker=locker).exists():
            locker.status = "available"
            locker.save(update_fields=["status", "updated_at"])

        return Response(
            {"message": "Reservation released successfully"},
            status=status.HTTP_200_OK,
        )
