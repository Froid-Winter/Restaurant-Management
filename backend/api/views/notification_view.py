from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from accounts.permissions import HasEmployee
from api.serializers.notification_serializer import NotificationSerializer
from notifications.models import Notification


class NotificationListAPIView(generics.ListAPIView):

    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated, HasEmployee]

    def get_queryset(self):
        return Notification.objects.filter(
            branch=self.request.user.employee.branch,
            sent=False,
        )
