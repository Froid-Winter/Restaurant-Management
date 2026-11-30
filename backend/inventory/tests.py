from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import Employee
from branches.models import Branch, Table, TableSeat
from inventory.models import InventoryItem, InventoryTransaction, MenuItemRecipe, Supplier
from menu.models import Menu, MenuItem, MenuSection
from orders.models import Meal, Order


class InventoryTests(APITestCase):
    def setUp(self):
        self.branch_a = Branch.objects.create(name="Branch A", address="A", phone="111")
        self.branch_b = Branch.objects.create(name="Branch B", address="B", phone="222")

        self.user = User.objects.create_user(username="mgr", password="pw")
        self.employee = Employee.objects.create(
            user=self.user, branch=self.branch_a, role="manager"
        )

        self.table = Table.objects.create(
            branch=self.branch_a, table_number=1, capacity=4
        )
        self.seat = TableSeat.objects.create(table=self.table, seat_number=1)

        menu_a = Menu.objects.create(branch=self.branch_a, title="Menu A")
        sec_a = MenuSection.objects.create(menu=menu_a, name="Mains")
        self.menu_item_a = MenuItem.objects.create(
            section=sec_a, name="Beef Lok Lak", price=Decimal("9.50")
        )

        menu_b = Menu.objects.create(branch=self.branch_b, title="Menu B")
        sec_b = MenuSection.objects.create(menu=menu_b, name="Mains")
        self.menu_item_b = MenuItem.objects.create(
            section=sec_b, name="Other", price=Decimal("9.50")
        )

    def test_create_inventory_item_and_supplier_without_branch_field(self):
        self.client.force_authenticate(user=self.user)
        res_item = self.client.post(
            "/api/inventory/items/",
            {
                "name": "Beef",
                "unit": "kg",
                "quantity_on_hand": "10.00",
                "low_stock_threshold": "2.00",
            },
            format="json",
        )
        self.assertEqual(res_item.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res_item.data["branch"], self.branch_a.id)

        res_sup = self.client.post(
            "/api/inventory/suppliers/",
            {"name": "Fresh Meat Co", "phone": "012000111"},
            format="json",
        )
        self.assertEqual(res_sup.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res_sup.data["branch"], self.branch_a.id)

    def test_recipe_cross_branch_menu_item_rejected_and_consumption_works(self):
        self.client.force_authenticate(user=self.user)
        inv = InventoryItem.objects.create(
            branch=self.branch_a,
            name="Beef",
            unit="kg",
            quantity_on_hand=Decimal("5.00"),
            low_stock_threshold=Decimal("1.00"),
        )

        res_bad = self.client.post(
            "/api/inventory/recipes/",
            {
                "menu_item": self.menu_item_b.id,
                "inventory_item": inv.id,
                "quantity_per_serving": "0.250",
            },
            format="json",
        )
        self.assertEqual(res_bad.status_code, status.HTTP_400_BAD_REQUEST)

        MenuItemRecipe.objects.create(
            menu_item=self.menu_item_a,
            inventory_item=inv,
            quantity_per_serving=Decimal("0.250"),
        )

        order = Order.objects.create(table=self.table, waiter=self.employee)
        meal = Meal.objects.create(order=order, seat=self.seat)
        res_mi = self.client.post(
            "/api/meal-items/",
            {"meal": meal.id, "menu_item": self.menu_item_a.id, "quantity": 2},
            format="json",
        )
        self.assertEqual(res_mi.status_code, status.HTTP_201_CREATED)

        inv.refresh_from_db()
        self.assertEqual(inv.quantity_on_hand, Decimal("4.50"))
        tx = InventoryTransaction.objects.get(inventory_item=inv)
        self.assertEqual(tx.created_by, self.employee)

        res_report = self.client.get("/api/inventory/consumption/daily/")
        self.assertEqual(res_report.status_code, status.HTTP_200_OK)

    def test_manual_out_cannot_exceed_stock_and_supplier_order_receive(self):
        self.client.force_authenticate(user=self.user)
        inv = InventoryItem.objects.create(
            branch=self.branch_a,
            name="Rice",
            unit="kg",
            quantity_on_hand=Decimal("2.00"),
            low_stock_threshold=Decimal("1.00"),
        )
        res_over = self.client.post(
            "/api/inventory/transactions/create/",
            {
                "inventory_item": inv.id,
                "transaction_type": "OUT",
                "quantity": "5.000",
                "reference_type": "adjustment",
            },
            format="json",
        )
        self.assertEqual(res_over.status_code, status.HTTP_400_BAD_REQUEST)

        supplier = Supplier.objects.create(name="Rice Co", branch=self.branch_a)
        res_order = self.client.post(
            "/api/inventory/supplier-orders/",
            {
                "supplier": supplier.id,
                "order_date": str(date.today()),
                "items": [
                    {
                        "inventory_item": inv.id,
                        "quantity": "10.000",
                        "unit_price": "1.50",
                    }
                ],
            },
            format="json",
        )
        self.assertEqual(res_order.status_code, status.HTTP_201_CREATED)
        order_id = res_order.data["id"]

        res_recv = self.client.post(
            f"/api/inventory/supplier-orders/{order_id}/receive/"
        )
        self.assertEqual(res_recv.status_code, status.HTTP_200_OK)
        inv.refresh_from_db()
        self.assertEqual(inv.quantity_on_hand, Decimal("12.00"))
