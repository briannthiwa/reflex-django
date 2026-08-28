from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    class Role(models.TextChoices):
        RETAILER = 'RETAILER', 'Retailer Staff'
        DISPATCHER = 'DISPATCHER', 'Dispatcher'
        RIDER = 'RIDER', 'Rider'
        ADMIN = 'ADMIN', 'Administrator'
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.RETAILER)
    phone = models.CharField(max_length=30, blank=True)

    def __str__(self):
        return self.get_full_name() or self.username
