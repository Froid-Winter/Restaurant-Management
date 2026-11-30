from django.contrib import admin

from .models import Reservation, Customer
# Register your models here.

admin.site.register(Reservation)
admin.site.register(Customer)