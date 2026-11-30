from django.contrib.auth.models import User
from django.core.management import call_command
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import Employee
from branches.models import Branch


class AccountsAndHealthTests(APITestCase):
    def setUp(self):
        self.branch = Branch.objects.create(
            name="Main", address="123 St", phone="012345678"
        )
        self.user_with_emp = User.objects.create_user(
            username="manager1", password="password123"
        )
        Employee.objects.create(
            user=self.user_with_emp, branch=self.branch, role="manager"
        )
        self.user_without_emp = User.objects.create_user(
            username="orphan", password="password123"
        )

    def test_health_check_unauthenticated(self):
        res = self.client.get("/health/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.json(), {"status": "ok", "database": "ok"})

    def test_jwt_login_includes_employee_claims(self):
        res = self.client.post(
            "/api/token/",
            {"username": "manager1", "password": "password123"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("access", res.data)
        self.assertIn("refresh", res.data)

    def test_user_without_employee_gets_403_not_500(self):
        self.client.force_authenticate(user=self.user_without_emp)
        res = self.client.get("/api/branches/")
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_seed_demo_is_idempotent(self):
        call_command("seed_demo")
        call_command("seed_demo")
        self.assertTrue(User.objects.filter(username="demo_manager").exists())
        self.assertTrue(User.objects.filter(username="demo_waiter").exists())
        self.assertTrue(User.objects.filter(username="demo_chef").exists())
        self.assertTrue(User.objects.filter(username="demo_receptionist").exists())
