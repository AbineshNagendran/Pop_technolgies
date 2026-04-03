from django.shortcuts import render

# Create your views here.
# apps/reservations/views.py

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from .models import Reservation
from apps.locker.models import Locker
from apps.user.permissions import IsAdmin

# ✅ Reserve Locker
class ReserveLockerView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            locker = Locker.objects.get(id=pk)
        except Locker.DoesNotExist:
            return Response({"error": "Locker not found"}, status=404)

        if locker.status == 'reserved':
            return Response({"error": "Locker already reserved"}, status=400)

        start_date = request.data.get('start_date')
        end_date = request.data.get('end_date')

        if not start_date or not end_date:
            return Response({"error": "Dates required"}, status=400)

        reservation = Reservation.objects.create(
            user=request.user,
            locker=locker,
            start_date=start_date,
            end_date=end_date
        )

        locker.status = 'reserved'
        locker.save()

        return Response({
            "message": "Locker reserved",
            "reservation_id": reservation.id
        }, status=201)


# apps/reservations/views.py

class ReservationDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            reservation = Reservation.objects.get(id=pk)
        except Reservation.DoesNotExist:
            return Response({
                "error": "Reservation not found"
            }, status=404)

        # user can only view their own reservation
        if request.user.role == "user":
            if reservation.user != request.user:
                return Response({
                    "error": "You are not allowed to view this reservation"
                }, status=403)

        # admin can view any reservation

        days = (reservation.end_date - reservation.start_date).days

        return Response({
            "id": reservation.id,
            "locker": reservation.locker.locker_number,
            "location": reservation.locker.location,
            "user": reservation.user.username,
            "days": days,
            "from": reservation.start_date,
            "to": reservation.end_date,
            "created_at": reservation.created_at
        }, status=200)




# ✅ List Reservations
class ReservationListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        if request.user.role == 'admin':
            reservations = Reservation.objects.all()
        else:
            reservations = Reservation.objects.filter(user=request.user)

        data = []

        for r in reservations:
            days = (r.end_date - r.start_date).days

            if request.user.role == 'admin':
                data.append({
                    "id": r.id,
                    "locker": r.locker.locker_number,
                    "location": r.locker.location,
                    "user": r.user.username,
                    "days": days,
                    "from": r.start_date,
                    "to": r.end_date
                })

            # 👤 USER RESPONSE
            else:
                data.append({
                    "locker": r.locker.locker_number,
                    "location": r.locker.location,
                    "days": days,
                    "from": r.start_date,
                    "to": r.end_date
                    
                })

        return Response(data)
    
    
    
    
    
class ReleaseReservationView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, pk):
        try:
            reservation = Reservation.objects.get(id=pk)
        except Reservation.DoesNotExist:
            return Response({
                "error": "Reservation not found"
            }, status=404)

        # 🔒 USER can cancel only their reservation
        if request.user.role == "user":
            if reservation.user != request.user:
                return Response({
                    "error": "You cannot cancel others reservation"
                }, status=403)

        # 🔓 ADMIN can cancel anything (no restriction)

        # ✅ make locker available again
        locker = reservation.locker
        locker.status = "available"
        locker.save()

        # ❌ delete reservation
        reservation.delete()

        return Response({
            "message": "Reservation cancelled successfully"
        }, status=200)