from django.contrib import admin

# Register your models here.
from .models import Branch, Table, TableSeat

admin.site.register(Branch)
admin.site.register(Table)
admin.site.register(TableSeat)