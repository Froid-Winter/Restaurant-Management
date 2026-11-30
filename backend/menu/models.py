from django.db import models

from branches.models import Branch

# Create your models here.
class Menu(models.Model):

    branch = models.ForeignKey(
        Branch,
        on_delete=models.CASCADE
    )

    title = models.CharField(max_length=100)

    def __str__(self):
        return self.title


class MenuSection(models.Model):

    menu = models.ForeignKey(
        Menu,
        on_delete=models.CASCADE,
        related_name='sections'
    )

    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class MenuItem(models.Model):

    section = models.ForeignKey(
        MenuSection,
        on_delete=models.CASCADE,
        related_name='items'
    )

    name = models.CharField(max_length=100)

    description = models.TextField(blank=True)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    available = models.BooleanField(default=True)

    def __str__(self):
        return self.name