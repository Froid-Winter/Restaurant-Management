from celery import shared_task

from notifications.services import create_upcoming_reservation_notifications


@shared_task
def send_reminders():
    upcoming_count, created_count = create_upcoming_reservation_notifications()
    return (
        f"Created {created_count} notification(s) for "
        f"{upcoming_count} upcoming reservation(s)"
    )
