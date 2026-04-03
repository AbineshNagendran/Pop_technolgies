from django.urls import path

from .viewsets import ReservationViewSet


reservation_list = ReservationViewSet.as_view({"get": "list", "post": "create"})
reservation_detail = ReservationViewSet.as_view({"get": "retrieve"})
reservation_release = ReservationViewSet.as_view({"put": "release"})

urlpatterns = [
    path("", reservation_list, name="reservation-list"),
    path("<int:pk>/", reservation_detail, name="reservation-detail"),
    path("<int:pk>/release/", reservation_release, name="reservation-release"),
]
