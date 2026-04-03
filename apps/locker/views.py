from django.shortcuts import render

# Create your views here.
# apps/lockers/views.py

from apps.reservations.models import Reservation
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Locker
from .serializers import LockerSerializer
from rest_framework.permissions import AllowAny, IsAuthenticated
from apps.user.permissions import IsAdmin


# ✅ Create Locker (Admin only)
class CreateLockerView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def post(self, request):
        serializer = LockerSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response({
                "message": "Locker created successfully",
                "data": serializer.data
            }, status=status.HTTP_201_CREATED)

        return Response({
            "error": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


# ✅ List All Lockers (User + Admin)
class LockerListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        lockers = Locker.objects.all()
        serializer = LockerSerializer(lockers, many=True)

        return Response({
            "message": "Locker list fetched",
            "data": serializer.data
        }, status=status.HTTP_200_OK)


# ✅ Get Single Locker
class LockerDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            locker = Locker.objects.get(id=pk)
        except Locker.DoesNotExist:
            return Response({
                "error": "Locker not found"
            }, status=status.HTTP_404_NOT_FOUND)

        serializer = LockerSerializer(locker)

        return Response({
            "data": serializer.data
        }, status=status.HTTP_200_OK)


# ✅ Update Locker (Admin only)
class UpdateLockerView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def put(self, request, pk):
        try:
            locker = Locker.objects.get(id=pk)
        except Locker.DoesNotExist:
            return Response({
                "error": "Locker not found"
            }, status=status.HTTP_404_NOT_FOUND)

        serializer = LockerSerializer(locker, data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response({
                "message": "Locker updated successfully",
                "data": serializer.data
            })

        return Response({
            "error": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


# ✅ Delete Locker (Admin only)
class DeleteLockerView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def delete(self, request, pk):
        try:
            locker = Locker.objects.get(id=pk)
        except Locker.DoesNotExist:
            return Response({
                "error": "Locker not found"
            }, status=404)

        if Reservation.objects.filter(locker=locker).exists():
            return Response({
                "error": "Locker has reservations and cannot be deleted"
            }, status=400)

        locker.delete()

        return Response({
            "message": "Locker deleted successfully"
        }, status=200)