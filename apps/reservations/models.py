

# Create your models here.
# apps/reservations/models.py

from django.db import models
from apps.user.models import User
from apps.locker.models import Locker
# from models import *

class Reservation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    locker = models.ForeignKey(Locker, on_delete=models.CASCADE)

    start_date = models.DateField()
    end_date = models.DateField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.locker.locker_number}"