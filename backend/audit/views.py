from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from accounts.permissions import IsManager
from audit.models import AuditLog
from audit.serializers import AuditLogSerializer


class AuditLogListAPIView(generics.ListAPIView):
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated, IsManager]

    def get_queryset(self):
        branch = self.request.user.employee.branch
        qs = AuditLog.objects.filter(branch=branch)

        action = self.request.query_params.get('action')
        resource_type = self.request.query_params.get('resource_type')
        if action:
            qs = qs.filter(action=action.upper())
        if resource_type:
            qs = qs.filter(resource_type__iexact=resource_type)

        return qs
