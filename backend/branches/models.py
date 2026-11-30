from django.db import models

# Create your models here.
class Branch(models.Model):
    name = models.CharField(max_length=100)
    address = models.TextField()
    phone = models.CharField(max_length=20)

    def __str__(self):
        return self.name
    
class Table(models.Model):

    STATUS_CHOICES = [
        ('available', 'Available'),
        ('reserved', 'Reserved'),
        ('occupied', 'Occupied'),
    ]

    branch = models.ForeignKey(
        Branch,
        on_delete=models.CASCADE,
        related_name='tables'
    )

    table_number = models.IntegerField()

    capacity = models.IntegerField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='available'
    )

    def __str__(self):
        return f"Table {self.table_number}"


class TableSeat(models.Model):

    table = models.ForeignKey(
        Table,
        on_delete=models.CASCADE,
        related_name='seats'
    )

    seat_number = models.IntegerField()

    def __str__(self):
        return f"Seat {self.seat_number} - Table {self.table.table_number}"