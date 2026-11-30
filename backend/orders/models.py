from django.db import models

from branches.models import Table, TableSeat
from menu.models import MenuItem
from accounts.models import Employee

# Create your models here.
class Order(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('preparing', 'Preparing'),
        ('served', 'Served'),
        ('completed', 'Completed'),
    ]

    table = models.ForeignKey(
        Table,
        on_delete=models.CASCADE
    )

    waiter = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(auto_now_add=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    def __str__(self):
        return f"Order #{self.id}"


class Meal(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='meals'
    )

    seat = models.ForeignKey(
        TableSeat,
        on_delete=models.CASCADE
    )

    def __str__(self):
        return f"Meal {self.id}"


class MealItem(models.Model):

    meal = models.ForeignKey(
        Meal,
        on_delete=models.CASCADE,
        related_name='items'
    )

    menu_item = models.ForeignKey(
        MenuItem,
        on_delete=models.CASCADE
    )

    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.menu_item.name