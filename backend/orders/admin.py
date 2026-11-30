from django.contrib import admin

from .models import Order, Meal, MealItem
# Register your models here.

admin.site.register(Order)
admin.site.register(Meal)
admin.site.register(MealItem)