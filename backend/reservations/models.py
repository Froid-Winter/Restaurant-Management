from django.db import models

from branches.models import Table

# Create your models here.
class Customer(models.Model):

    full_name = models.CharField(max_length=100)

    phone = models.CharField(max_length=20)

    email = models.EmailField(blank=True)

    def __str__(self):
        return self.full_name


class Reservation(models.Model):

    STATUS_CHOICES = [
        ('reserved', 'Reserved'),
        ('checked_in', 'Checked In'),
        ('cancelled', 'Cancelled'),
    ]

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE
    )

    table = models.ForeignKey(
        Table,
        on_delete=models.CASCADE
    )

    reservation_time = models.DateTimeField()

    guests = models.IntegerField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='reserved'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer.full_name}"