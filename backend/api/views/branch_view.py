from rest_framework import generics

from branches.models import Branch
from api.serializers.branch_serializer import BranchSerializer

from rest_framework.permissions import IsAuthenticated

from accounts.permissions import HasEmployee

class BranchListAPIView(generics.ListAPIView):

    serializer_class = BranchSerializer
    permission_classes = [IsAuthenticated, HasEmployee]

    def get_queryset(self):
        return Branch.objects.filter(
            pk=self.request.user.employee.branch.pk
        )