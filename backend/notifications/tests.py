from datetime import timedelta

from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import Employee
from branches.models import Branch, Table
from notifications.models import Notification
from notifications.services import create_upcoming_reservation_notifications
from reservations.models import Customer, Reservation


class NotificationTests(APITestCase):
    def setUp(self):
        self.branch_a = Branch.objects.create(name="Branch A", address="A", phone="111")
        self.branch_b = Branch.objects.create(name="Branch B", address="B", phone="222")

        self.table_a = Table.objects.create(branch=self.branch_a, table_number=1, capacity=4)
        self.table_b = Table.objects.create(branch=self.branch_b, table_number=2, capacity=4)

        self.user_a = User.objects.create_user(username="user_a", password="pw")
        Employee.objects.create(user=self.user_a, branch=self.branch_a, role="waiter")

        self.cust_a = Customer.objects.create(full_name="Alice", phone="111")
        self.cust_b = Customer.objects.create(full_name="Bob", phone="222")

    def test_notifications_are_branch_isolated_and_deduplicated(self):
        soon = timezone.now() + timedelta(minutes=15)
        Reservation.objects.create(
            customer=self.cust_a, table=self.table_a, reservation_time=soon, guests=2
        )
        Reservation.objects.create(
            customer=self.cust_b, table=self.table_b, reservation_time=soon, guests=2
        )

        _, created1 = create_upcoming_reservation_notifications()
        self.assertEqual(created1, 2)

        # Marking one sent should NOT cause a duplicate on re-run
        Notification.objects.filter(customer_name="Alice").update(sent=True)
        _, created2 = create_upcoming_reservation_notifications()
        self.assertEqual(created2, 0)

        # Reset Alice to unsent and verify Branch A only sees Alice
        Notification.objects.filter(customer_name="Alice").update(sent=False)
        self.client.force_authenticate(user=self.user_a)
        res = self.client.get("/api/notifications/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        names = [n["customer_name"] for n in res.data]
        self.assertEqual(names, ["Alice"])
