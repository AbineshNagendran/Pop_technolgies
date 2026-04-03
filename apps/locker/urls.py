from django.urls import path

from .viewsets import LockerViewSet


locker_list = LockerViewSet.as_view({"get": "list", "post": "create"})
locker_detail = LockerViewSet.as_view(
    {"get": "retrieve", "put": "update", "patch": "partial_update", "delete": "destroy"}
)

urlpatterns = [
    path("", locker_list, name="locker-list"),
    path("<int:pk>/", locker_detail, name="locker-detail"),
]
