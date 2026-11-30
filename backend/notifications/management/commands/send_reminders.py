from django.core.management.base import BaseCommand

from notifications.services import create_upcoming_reservation_notifications


class Command(BaseCommand):
    help = "Create notifications for upcoming reservations"

    def handle(self, *args, **options):
        _, created = create_upcoming_reservation_notifications()
        self.stdout.write(
            self.style.SUCCESS(
                f"Created {created} notification(s) for upcoming reservations"
            )
        )
