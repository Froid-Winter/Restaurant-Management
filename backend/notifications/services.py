from datetime import timedelta

from django.utils import timezone

from notifications.models import Notification
from reservations.models import Reservation


def create_upcoming_reservation_notifications(window_minutes=30):
    """Create reminder notifications for upcoming reservations within the window.

    Returns a tuple of ``(upcoming_count, created_count)``.
    """
    now = timezone.now()
    reminder_window = now + timedelta(minutes=window_minutes)

    upcoming = Reservation.objects.select_related(
        "customer", "table", "table__branch"
    ).filter(
        reservation_time__gte=now,
        reservation_time__lte=reminder_window,
        status="reserved",
    )

    created_count = 0
    for reservation in upcoming:
        local_time = timezone.localtime(reservation.reservation_time)
        message = (
            f"Reminder: Your reservation for "
            f"{reservation.guests} guests at "
            f"Table {reservation.table.table_number} "
            f"({reservation.table.branch.name}) "
            f"is at {local_time.strftime('%H:%M')}."
        )
        _, was_created = Notification.objects.get_or_create(
            reservation=reservation,
            defaults={
                "branch": reservation.table.branch,
                "customer_name": reservation.customer.full_name,
                "message": message,
                "sent": False,
            },
        )
        if was_created:
            created_count += 1

    return upcoming.count(), created_count
