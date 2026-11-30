from django.contrib import admin

from inventory.models import (
    InventoryItem,
    MenuItemRecipe,
    InventoryTransaction,
    Supplier,
    SupplierOrder,
    SupplierOrderItem,
)


@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'quantity_on_hand', 'unit',
        'low_stock_threshold', 'branch',
    ]
    list_filter = ['branch', 'unit']
    search_fields = ['name']


@admin.register(MenuItemRecipe)
class MenuItemRecipeAdmin(admin.ModelAdmin):
    list_display = ['menu_item', 'inventory_item', 'quantity_per_serving']
    list_filter = ['menu_item__section__menu__branch']


@admin.register(InventoryTransaction)
class InventoryTransactionAdmin(admin.ModelAdmin):
    list_display = [
        'created_at', 'inventory_item', 'transaction_type',
        'quantity', 'reference_type', 'created_by',
    ]
    list_filter = ['transaction_type', 'reference_type']
    readonly_fields = ['created_at', 'created_by']

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['name', 'contact_person', 'phone', 'branch']
    list_filter = ['branch']
    search_fields = ['name', 'contact_person']


class SupplierOrderItemInline(admin.TabularInline):
    model = SupplierOrderItem
    extra = 1


@admin.register(SupplierOrder)
class SupplierOrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'supplier', 'order_date', 'status', 'created_by']
    list_filter = ['status', 'order_date']
    inlines = [SupplierOrderItemInline]
