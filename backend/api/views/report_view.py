from datetime import timedelta
from decimal import Decimal

from django.db.models import Count, F, Sum
from django.db.models.functions import ExtractHour
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsManager
from api.utils import parse_date_range
from billing.models import Payment
from orders.models import MealItem, Order
from reservations.models import Reservation


class BaseReportAPIView(APIView):
    permission_classes = [IsAuthenticated, IsManager]

    def get_date_range(self):
        raise NotImplementedError

    def get_report_data(self, start, end, label, branch):
        total_orders = Order.objects.filter(
            table__branch=branch,
            created_at__gte=start,
            created_at__lt=end,
        ).count()

        reservations = Reservation.objects.filter(
            table__branch=branch,
            created_at__gte=start,
            created_at__lt=end,
        ).count()

        payments = Payment.objects.filter(
            bill__order__table__branch=branch,
            payment_date__gte=start,
            payment_date__lt=end,
        )

        revenue = payments.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")

        method_totals = (
            payments.values("method")
            .annotate(total=Sum("amount"))
        )
        payment_methods = {
            row["method"]: float(row["total"])
            for row in method_totals
        }

        total_paid_orders = payments.values("bill__order").distinct().count()
        avg_order_value = (
            round(float(revenue) / total_paid_orders, 2)
            if total_paid_orders > 0
            else 0
        )

        return {
            "date": label,
            "orders": total_orders,
            "reservations": reservations,
            "revenue": revenue,
            "avg_order_value": avg_order_value,
            "payment_methods": payment_methods,
        }

    def get(self, request):
        start, end, label = self.get_date_range()
        branch = request.user.employee.branch
        data = self.get_report_data(start, end, label, branch)
        return Response(data)


class DailyReportAPIView(BaseReportAPIView):
    def get_date_range(self):
        now = timezone.localtime(timezone.now())
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=1)
        return start, end, now.strftime("%Y-%m-%d")


class WeeklyReportAPIView(BaseReportAPIView):
    def get_date_range(self):
        now = timezone.localtime(timezone.now())
        start = now - timedelta(days=now.weekday())
        start = start.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(weeks=1)
        label = f"{start.strftime('%Y-%m-%d')} - {end.strftime('%Y-%m-%d')}"
        return start, end, label


class MonthlyReportAPIView(BaseReportAPIView):
    def get_date_range(self):
        now = timezone.localtime(timezone.now())
        start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if now.month == 12:
            end = start.replace(year=now.year + 1, month=1)
        else:
            end = start.replace(month=now.month + 1)
        return start, end, now.strftime("%Y-%m")


class YearlyReportAPIView(BaseReportAPIView):
    def get_date_range(self):
        now = timezone.localtime(timezone.now())
        start = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
        end = start.replace(year=now.year + 1)
        return start, end, str(now.year)


class TopItemsReportAPIView(APIView):
    permission_classes = [IsAuthenticated, IsManager]

    def get(self, request):
        branch = request.user.employee.branch
        start, end = parse_date_range(request)

        limit_raw = request.query_params.get("limit", "10")
        try:
            limit = int(limit_raw)
        except (TypeError, ValueError):
            raise ValidationError({"limit": "limit must be a positive integer."})
        if limit < 1:
            raise ValidationError({"limit": "limit must be at least 1."})

        items = (
            MealItem.objects.filter(
                meal__order__table__branch=branch,
                meal__order__created_at__gte=start,
                meal__order__created_at__lt=end,
            )
            .values("menu_item__id", "menu_item__name", "menu_item__section__name")
            .annotate(total_quantity=Sum("quantity"))
            .annotate(revenue=Sum(F("quantity") * F("menu_item__price")))
            .order_by("-total_quantity")[:limit]
        )

        return Response({
            "start": start.isoformat(),
            "end": end.isoformat(),
            "items": [
                {
                    "item_id": item["menu_item__id"],
                    "name": item["menu_item__name"],
                    "section": item["menu_item__section__name"],
                    "quantity": item["total_quantity"],
                    "revenue": float(item["revenue"] or 0),
                }
                for item in items
            ],
        })


class PeakHoursReportAPIView(APIView):
    permission_classes = [IsAuthenticated, IsManager]

    def get(self, request):
        branch = request.user.employee.branch
        start, end = parse_date_range(request)

        peak_hours = (
            Order.objects.filter(
                table__branch=branch,
                created_at__gte=start,
                created_at__lt=end,
            )
            .annotate(hour=ExtractHour("created_at"))
            .values("hour")
            .annotate(count=Count("id"))
            .order_by("-count")
        )

        return Response({
            "start": start.isoformat(),
            "end": end.isoformat(),
            "peak_hours": [
                {"hour": ph["hour"], "orders": ph["count"]}
                for ph in peak_hours
            ],
        })


class MostReservedTablesReportAPIView(APIView):
    permission_classes = [IsAuthenticated, IsManager]

    def get(self, request):
        branch = request.user.employee.branch
        start, end = parse_date_range(request)

        tables = (
            Reservation.objects.filter(
                table__branch=branch,
                created_at__gte=start,
                created_at__lt=end,
            )
            .values("table__id", "table__table_number")
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        return Response({
            "start": start.isoformat(),
            "end": end.isoformat(),
            "tables": [
                {
                    "table_id": t["table__id"],
                    "table_number": t["table__table_number"],
                    "reservations": t["total"],
                }
                for t in tables
            ],
        })
