from decimal import Decimal

from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import Employee
from billing.models import Bill
from branches.models import Branch, Table, TableSeat
from menu.models import Menu, MenuItem, MenuSection
from orders.models import Meal, Order


class OrderWorkflowTests(APITestCase):
    def setUp(self):
        self.branch_a = Branch.objects.create(name="Branch A", address="A", phone="111")
        self.branch_b = Branch.objects.create(name="Branch B", address="B", phone="222")

        self.table_a = Table.objects.create(
            branch=self.branch_a, table_number=1, capacity=4, status="available"
        )
        self.seat_a = TableSeat.objects.create(table=self.table_a, seat_number=1)

        self.table_b = Table.objects.create(
            branch=self.branch_b, table_number=1, capacity=4, status="available"
        )
        self.seat_b = TableSeat.objects.create(table=self.table_b, seat_number=1)

        self.waiter_user = User.objects.create_user(username="waiter", password="pw")
        self.waiter = Employee.objects.create(
            user=self.waiter_user, branch=self.branch_a, role="waiter"
        )
        self.chef_user = User.objects.create_user(username="chef", password="pw")
        self.chef = Employee.objects.create(
            user=self.chef_user, branch=self.branch_a, role="chef"
        )
        self.other_waiter_user = User.objects.create_user(username="waiter_b", password="pw")
        self.other_waiter = Employee.objects.create(
            user=self.other_waiter_user, branch=self.branch_b, role="waiter"
        )

        menu_a = Menu.objects.create(branch=self.branch_a, title="Menu A")
        sec_a = MenuSection.objects.create(menu=menu_a, name="Mains")
        self.item_a = MenuItem.objects.create(
            section=sec_a, name="Lok Lak", price=Decimal("10.00"), available=True
        )
        self.item_unavailable = MenuItem.objects.create(
            section=sec_a, name="Sold Out Dish", price=Decimal("8.00"), available=False
        )

        menu_b = Menu.objects.create(branch=self.branch_b, title="Menu B")
        sec_b = MenuSection.objects.create(menu=menu_b, name="Mains")
        self.item_b = MenuItem.objects.create(
            section=sec_b, name="Other Dish", price=Decimal("12.00"), available=True
        )

    def test_create_order_defaults_waiter_and_occupies_table(self):
        self.client.force_authenticate(user=self.waiter_user)
        res = self.client.post(
            "/api/orders/", {"table": self.table_a.id}, format="json"
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["waiter"], self.waiter.id)
        self.table_a.refresh_from_db()
        self.assertEqual(self.table_a.status, "occupied")

    def test_cross_branch_order_meal_and_item_rejected(self):
        self.client.force_authenticate(user=self.waiter_user)
        res_table = self.client.post(
            "/api/orders/", {"table": self.table_b.id}, format="json"
        )
        self.assertEqual(res_table.status_code, status.HTTP_400_BAD_REQUEST)

        res_waiter = self.client.post(
            "/api/orders/",
            {"table": self.table_a.id, "waiter": self.other_waiter.id},
            format="json",
        )
        self.assertEqual(res_waiter.status_code, status.HTTP_400_BAD_REQUEST)

        order = Order.objects.create(table=self.table_a, waiter=self.waiter)
        res_seat = self.client.post(
            "/api/meals/",
            {"order": order.id, "seat": self.seat_b.id},
            format="json",
        )
        self.assertEqual(res_seat.status_code, status.HTTP_400_BAD_REQUEST)

        meal = Meal.objects.create(order=order, seat=self.seat_a)
        res_item_branch = self.client.post(
            "/api/meal-items/",
            {"meal": meal.id, "menu_item": self.item_b.id, "quantity": 1},
            format="json",
        )
        self.assertEqual(res_item_branch.status_code, status.HTTP_400_BAD_REQUEST)

        res_item_unavail = self.client.post(
            "/api/meal-items/",
            {"meal": meal.id, "menu_item": self.item_unavailable.id, "quantity": 1},
            format="json",
        )
        self.assertEqual(res_item_unavail.status_code, status.HTTP_400_BAD_REQUEST)

        res_item_zero = self.client.post(
            "/api/meal-items/",
            {"meal": meal.id, "menu_item": self.item_a.id, "quantity": 0},
            format="json",
        )
        self.assertEqual(res_item_zero.status_code, status.HTTP_400_BAD_REQUEST)

    def test_kitchen_transitions_and_auto_bill_generation(self):
        self.client.force_authenticate(user=self.waiter_user)
        order = Order.objects.create(table=self.table_a, waiter=self.waiter)
        meal = Meal.objects.create(order=order, seat=self.seat_a)
        self.client.post(
            "/api/meal-items/",
            {"meal": meal.id, "menu_item": self.item_a.id, "quantity": 2},
            format="json",
        )

        self.client.force_authenticate(user=self.chef_user)
        res_bad = self.client.patch(
            f"/api/kitchen/orders/{order.id}/status/",
            {"status": "served"},
            format="json",
        )
        self.assertEqual(res_bad.status_code, status.HTTP_400_BAD_REQUEST)

        res_prep = self.client.patch(
            f"/api/kitchen/orders/{order.id}/status/",
            {"status": "preparing"},
            format="json",
        )
        self.assertEqual(res_prep.status_code, status.HTTP_200_OK)

        res_served = self.client.patch(
            f"/api/kitchen/orders/{order.id}/status/",
            {"status": "served"},
            format="json",
        )
        self.assertEqual(res_served.status_code, status.HTTP_200_OK)

        bill = Bill.objects.get(order=order)
        self.assertEqual(bill.total_amount, Decimal("20.00"))
        self.assertFalse(bill.paid)
