from datetime import timedelta

from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import Employee
from branches.models import Branch, Table
from reservations.models import Customer, Reservation


class ReservationTests(APITestCase):
    def setUp(self):
        self.branch_a = Branch.objects.create(name="Branch A", address="A", phone="111")
        self.branch_b = Branch.objects.create(name="Branch B", address="B", phone="222")

        self.table_a = Table.objects.create(
            branch=self.branch_a, table_number=1, capacity=4, status="available"
        )
        self.table_b = Table.objects.create(
            branch=self.branch_b, table_number=1, capacity=4, status="available"
        )

        self.recep_user = User.objects.create_user(username="recep", password="pw")
        Employee.objects.create(
            user=self.recep_user, branch=self.branch_a, role="receptionist"
        )

        self.waiter_user = User.objects.create_user(username="waiter", password="pw")
        Employee.objects.create(
            user=self.waiter_user, branch=self.branch_a, role="waiter"
        )

        self.customer = Customer.objects.create(
            full_name="Sok Dara", phone="099111222", email="dara@example.com"
        )
        self.future_time = (timezone.now() + timedelta(days=1)).replace(
            hour=18, minute=0, second=0, microsecond=0
        )

    def test_create_reservation_with_customer_details_like_frontend(self):
        self.client.force_authenticate(user=self.recep_user)
        res = self.client.post(
            "/api/reservations/",
            {
                "customer_name": "Chanthy",
                "phone": "088777666",
                "email": "chanthy@example.com",
                "table": self.table_a.id,
                "reservation_time": self.future_time.isoformat(),
                "guests": 2,
            },
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["customer_full_name"], "Chanthy")
        self.assertTrue(Customer.objects.filter(phone="088777666").exists())

    def test_cross_branch_reservation_rejected(self):
        self.client.force_authenticate(user=self.recep_user)
        res = self.client.post(
            "/api/reservations/",
            {
                "customer": self.customer.id,
                "table": self.table_b.id,
                "reservation_time": self.future_time.isoformat(),
                "guests": 2,
            },
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_over_capacity_and_overlap_rejected(self):
        self.client.force_authenticate(user=self.recep_user)
        res_over = self.client.post(
            "/api/reservations/",
            {
                "customer": self.customer.id,
                "table": self.table_a.id,
                "reservation_time": self.future_time.isoformat(),
                "guests": 6,
            },
            format="json",
        )
        self.assertEqual(res_over.status_code, status.HTTP_400_BAD_REQUEST)

        Reservation.objects.create(
            customer=self.customer,
            table=self.table_a,
            reservation_time=self.future_time,
            guests=2,
        )
        res_overlap = self.client.post(
            "/api/reservations/",
            {
                "customer": self.customer.id,
                "table": self.table_a.id,
                "reservation_time": (self.future_time + timedelta(minutes=30)).isoformat(),
                "guests": 2,
            },
            format="json",
        )
        self.assertEqual(res_overlap.status_code, status.HTTP_400_BAD_REQUEST)

    def test_checkin_and_cancel_workflow(self):
        self.client.force_authenticate(user=self.recep_user)
        reservation = Reservation.objects.create(
            customer=self.customer,
            table=self.table_a,
            reservation_time=self.future_time,
            guests=2,
        )

        res_checkin = self.client.post(f"/api/reservations/{reservation.id}/checkin/")
        self.assertEqual(res_checkin.status_code, status.HTTP_200_OK)
        self.table_a.refresh_from_db()
        self.assertEqual(self.table_a.status, "occupied")

        res_cancel = self.client.post(f"/api/reservations/{reservation.id}/cancel/")
        self.assertEqual(res_cancel.status_code, status.HTTP_400_BAD_REQUEST)

    def test_available_tables_bad_date_returns_400(self):
        self.client.force_authenticate(user=self.recep_user)
        res = self.client.get("/api/tables/available/?reservation_time=not-a-date")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_waiter_cannot_access_reservations(self):
        self.client.force_authenticate(user=self.waiter_user)
        res = self.client.get("/api/reservations/")
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)
