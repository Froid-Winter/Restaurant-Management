from decimal import Decimal

from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import Employee
from billing.models import Bill, Payment
from branches.models import Branch, Table, TableSeat
from menu.models import Menu, MenuItem, MenuSection
from orders.models import Meal, MealItem, Order


class BillingAndReportsTests(APITestCase):
    def setUp(self):
        self.branch = Branch.objects.create(name="Main", address="123", phone="111")
        self.other_branch = Branch.objects.create(name="Other", address="456", phone="222")

        self.table = Table.objects.create(
            branch=self.branch, table_number=1, capacity=4, status="occupied"
        )
        self.seat = TableSeat.objects.create(table=self.table, seat_number=1)

        self.manager_user = User.objects.create_user(username="mgr", password="pw")
        self.manager = Employee.objects.create(
            user=self.manager_user, branch=self.branch, role="manager"
        )
        self.waiter_user = User.objects.create_user(username="wtr", password="pw")
        self.waiter = Employee.objects.create(
            user=self.waiter_user, branch=self.branch, role="waiter"
        )

        menu = Menu.objects.create(branch=self.branch, title="Menu")
        sec = MenuSection.objects.create(menu=menu, name="Mains")
        self.menu_item = MenuItem.objects.create(
            section=sec, name="Amok", price=Decimal("12.50"), available=True
        )

        self.order = Order.objects.create(table=self.table, waiter=self.waiter, status="served")
        meal = Meal.objects.create(order=self.order, seat=self.seat)
        MealItem.objects.create(meal=meal, menu_item=self.menu_item, quantity=2)

    def test_create_bill_from_order_and_process_payment(self):
        self.client.force_authenticate(user=self.waiter_user)

        res_bill = self.client.post(
            "/api/bills/", {"order": self.order.id}, format="json"
        )
        self.assertEqual(res_bill.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Decimal(res_bill.data["total_amount"]), Decimal("25.00"))
        bill_id = res_bill.data["id"]

        # Insufficient payment must NOT persist a Payment row
        res_short = self.client.post(
            "/api/payments/",
            {"bill": bill_id, "amount": "10.00", "method": "cash"},
            format="json",
        )
        self.assertEqual(res_short.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Payment.objects.count(), 0)

        # Full payment succeeds, marks bill paid, completes order, frees table
        res_pay = self.client.post(
            "/api/payments/",
            {"bill": bill_id, "amount": "25.00", "method": "card"},
            format="json",
        )
        self.assertEqual(res_pay.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Payment.objects.count(), 1)

        bill = Bill.objects.get(pk=bill_id)
        self.assertTrue(bill.paid)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, "completed")
        self.table.refresh_from_db()
        self.assertEqual(self.table.status, "available")

        # Duplicate payment on paid bill is rejected
        res_dup = self.client.post(
            "/api/payments/",
            {"bill": bill_id, "amount": "25.00", "method": "cash"},
            format="json",
        )
        self.assertEqual(res_dup.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Payment.objects.count(), 1)

    def test_dashboard_and_reports_on_sqlite(self):
        bill = Bill.objects.create(order=self.order, total_amount=Decimal("25.00"), paid=True)
        Payment.objects.create(bill=bill, amount=Decimal("25.00"), method="cash")

        self.client.force_authenticate(user=self.manager_user)
        for url in [
            "/api/dashboard/",
            "/api/reports/daily/",
            "/api/reports/weekly/",
            "/api/reports/monthly/",
            "/api/reports/yearly/",
            "/api/reports/top-items/",
            "/api/reports/peak-hours/",
            "/api/reports/most-reserved-tables/",
        ]:
            res = self.client.get(url)
            self.assertEqual(res.status_code, status.HTTP_200_OK, msg=f"Failed for {url}")

        res_bad_date = self.client.get("/api/reports/top-items/?start=invalid-date")
        self.assertEqual(res_bad_date.status_code, status.HTTP_400_BAD_REQUEST)

        res_bad_limit = self.client.get("/api/reports/top-items/?limit=abc")
        self.assertEqual(res_bad_limit.status_code, status.HTTP_400_BAD_REQUEST)
