from datetime import timedelta
from decimal import Decimal

from django.db.models import Count, Sum
from django.db.models.functions import ExtractHour
from django.utils import timezone
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import HasEmployee
from billing.models import Payment
from branches.models import Table
from orders.models import MealItem, Order
from reservations.models import Reservation


class DashboardAPIView(APIView):
    permission_classes = [IsAuthenticated, HasEmployee]

    def get(self, request):
        branch = request.user.employee.branch
        now = timezone.localtime(timezone.now())

        # All-time totals
        total_orders = Order.objects.filter(table__branch=branch).count()
        total_reservations = Reservation.objects.filter(table__branch=branch).count()
        available_tables = Table.objects.filter(branch=branch, status="available").count()

        branch_payments = Payment.objects.filter(bill__order__table__branch=branch)
        revenue = branch_payments.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")

        # Daily revenue
        day_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        daily_revenue = (
            branch_payments.filter(payment_date__gte=day_start, payment_date__lt=day_end)
            .aggregate(total=Sum("amount"))["total"]
            or Decimal("0.00")
        )

        # Weekly revenue
        week_start = (now - timedelta(days=now.weekday())).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        week_end = week_start + timedelta(weeks=1)
        weekly_revenue = (
            branch_payments.filter(payment_date__gte=week_start, payment_date__lt=week_end)
            .aggregate(total=Sum("amount"))["total"]
            or Decimal("0.00")
        )

        # Monthly revenue
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if now.month == 12:
            month_end = month_start.replace(year=now.year + 1, month=1)
        else:
            month_end = month_start.replace(month=now.month + 1)
        monthly_revenue = (
            branch_payments.filter(payment_date__gte=month_start, payment_date__lt=month_end)
            .aggregate(total=Sum("amount"))["total"]
            or Decimal("0.00")
        )

        # Daily orders count
        daily_orders = Order.objects.filter(
            table__branch=branch,
            created_at__gte=day_start,
            created_at__lt=day_end,
        ).count()

        # Top selling items (today)
        top_items = (
            MealItem.objects.filter(
                meal__order__table__branch=branch,
                meal__order__created_at__gte=day_start,
                meal__order__created_at__lt=day_end,
            )
            .values("menu_item__id", "menu_item__name")
            .annotate(total_quantity=Sum("quantity"))
            .order_by("-total_quantity")[:5]
        )

        # Peak hours (today)
        peak_hours = (
            Order.objects.filter(
                table__branch=branch,
                created_at__gte=day_start,
                created_at__lt=day_end,
            )
            .annotate(hour=ExtractHour("created_at"))
            .values("hour")
            .annotate(count=Count("id"))
            .order_by("-count")[:5]
        )

        # Most reserved tables (today)
        most_reserved_tables = (
            Reservation.objects.filter(
                table__branch=branch,
                created_at__gte=day_start,
                created_at__lt=day_end,
            )
            .values("table__id", "table__table_number")
            .annotate(total=Count("id"))
            .order_by("-total")[:5]
        )

        return Response({
            "total_orders": total_orders,
            "total_reservations": total_reservations,
            "available_tables": available_tables,
            "revenue": revenue,
            "daily_revenue": daily_revenue,
            "weekly_revenue": weekly_revenue,
            "monthly_revenue": monthly_revenue,
            "daily_orders": daily_orders,
            "top_items": [
                {
                    "item_id": item["menu_item__id"],
                    "name": item["menu_item__name"],
                    "quantity": item["total_quantity"],
                }
                for item in top_items
            ],
            "peak_hours": [
                {"hour": ph["hour"], "orders": ph["count"]}
                for ph in peak_hours
            ],
            "most_reserved_tables": [
                {
                    "table_id": t["table__id"],
                    "table_number": t["table__table_number"],
                    "reservations": t["total"],
                }
                for t in most_reserved_tables
            ],
        })
