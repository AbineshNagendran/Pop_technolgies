from django.db import models

# Create your models here.
class Locker(models.Model):
    locker_number = models.CharField(max_length=50)
    location = models.CharField(max_length=100)

    capacity = models.IntegerField()   # 👈 NEW FIELD

    price_per_day = models.DecimalField(max_digits=6, decimal_places=2)

    status = models.CharField(
        max_length=20,
        choices=[('available', 'Available'), ('reserved', 'Reserved')],
        default='available'
    )
    
    
    created_at = models.DateTimeField(auto_now_add=True)    # ADD
    updated_at = models.DateTimeField(auto_now=True)   
    
    
    def __str__(self):
        return f"Locker {self.locker_number} - {self.location}"