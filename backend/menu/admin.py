from django.contrib import admin

# Register your models here.
from .models import Menu, MenuSection, MenuItem

admin.site.register(Menu)
admin.site.register(MenuSection)
admin.site.register(MenuItem)