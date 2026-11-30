from django.db import models
from django.contrib.auth.models import User
from branches.models import Branch


class Employee(models.Model):

    ROLE_CHOICES = [
        ('manager', 'Manager'),
        ('receptionist', 'Receptionist'),
        ('waiter', 'Waiter'),
        ('chef', 'Chef'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    branch = models.ForeignKey(
        Branch,
        on_delete=models.CASCADE
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES
    )

    phone = models.CharField(
        max_length=20,
        blank=True
    )

    def __str__(self):
        return f"{self.user.username} ({self.role})"