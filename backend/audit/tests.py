from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import Employee
from audit.models import AuditLog
from branches.models import Branch, Table


class AuditJwtActorTests(APITestCase):
    def setUp(self):
        self.branch = Branch.objects.create(name="Main", address="123", phone="111")
        self.table = Table.objects.create(branch=self.branch, table_number=1, capacity=4)

        self.manager_user = User.objects.create_user(username="mgr", password="pw")
        self.manager = Employee.objects.create(
            user=self.manager_user, branch=self.branch, role="manager"
        )
        self.waiter_user = User.objects.create_user(username="waiter", password="pw")
        self.waiter = Employee.objects.create(
            user=self.waiter_user, branch=self.branch, role="waiter"
        )

    def test_jwt_request_records_actor_in_audit_log(self):
        token_res = self.client.post(
            "/api/token/",
            {"username": "waiter", "password": "pw"},
            format="json",
        )
        access = token_res.data["access"]

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        order_res = self.client.post(
            "/api/orders/", {"table": self.table.id}, format="json"
        )
        self.assertEqual(order_res.status_code, status.HTTP_201_CREATED)

        audit_entry = AuditLog.objects.filter(
            resource_type="Order", resource_id=order_res.data["id"]
        ).first()
        self.assertIsNotNone(audit_entry)
        self.assertEqual(audit_entry.actor, self.waiter)

        # Verify manager can retrieve audit log with actor_name populated
        mgr_token = self.client.post(
            "/api/token/",
            {"username": "mgr", "password": "pw"},
            format="json",
        ).data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {mgr_token}")
        logs_res = self.client.get("/api/audit-logs/")
        self.assertEqual(logs_res.status_code, status.HTTP_200_OK)
        self.assertTrue(any(log["actor_name"] == "waiter" for log in logs_res.data))
