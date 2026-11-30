from django.db import models

from branches.models import Branch
from menu.models import MenuItem
from accounts.models import Employee


class InventoryItem(models.Model):

    UNIT_CHOICES = [
        ('kg', 'Kilogram'),
        ('g', 'Gram'),
        ('pcs', 'Pieces'),
        ('liters', 'Liters'),
        ('ml', 'Milliliters'),
        ('packs', 'Packs'),
    ]

    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    unit = models.CharField(max_length=20, choices=UNIT_CHOICES)
    quantity_on_hand = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    low_stock_threshold = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='inventory_items')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['name', 'branch']

    def __str__(self):
        return f"{self.name} ({self.quantity_on_hand} {self.unit})"


class MenuItemRecipe(models.Model):

    menu_item = models.ForeignKey(
        MenuItem, on_delete=models.CASCADE, related_name='recipes',
    )
    inventory_item = models.ForeignKey(
        InventoryItem, on_delete=models.CASCADE, related_name='recipes',
    )
    quantity_per_serving = models.DecimalField(max_digits=10, decimal_places=3)

    class Meta:
        unique_together = ['menu_item', 'inventory_item']

    def __str__(self):
        return f"{self.menu_item.name} → {self.quantity_per_serving} {self.inventory_item.unit} {self.inventory_item.name}"


class InventoryTransaction(models.Model):

    TRANSACTION_TYPES = [
        ('IN', 'Inbound'),
        ('OUT', 'Outbound'),
    ]

    REFERENCE_TYPES = [
        ('purchase', 'Purchase'),
        ('consumption', 'Consumption'),
        ('adjustment', 'Adjustment'),
    ]

    inventory_item = models.ForeignKey(
        InventoryItem, on_delete=models.CASCADE, related_name='transactions',
    )
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    quantity = models.DecimalField(max_digits=10, decimal_places=3)
    reference_type = models.CharField(max_length=20, choices=REFERENCE_TYPES)
    reference_id = models.PositiveIntegerField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(
        Employee, on_delete=models.SET_NULL, null=True, blank=True,
    )

    def __str__(self):
        return f"{self.transaction_type} {self.quantity} of {self.inventory_item.name}"


class Supplier(models.Model):

    name = models.CharField(max_length=100)
    contact_person = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='suppliers')

    def __str__(self):
        return self.name


class SupplierOrder(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('ordered', 'Ordered'),
        ('received', 'Received'),
        ('cancelled', 'Cancelled'),
    ]

    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='orders')
    order_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(
        Employee, on_delete=models.SET_NULL, null=True, blank=True,
    )

    def __str__(self):
        return f"Order #{self.id} from {self.supplier.name}"


class SupplierOrderItem(models.Model):

    supplier_order = models.ForeignKey(
        SupplierOrder, on_delete=models.CASCADE, related_name='items',
    )
    inventory_item = models.ForeignKey(InventoryItem, on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=10, decimal_places=3)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity}x {self.inventory_item.name}"
