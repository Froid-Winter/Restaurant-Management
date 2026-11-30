from django.db import models


class AuditLog(models.Model):

    ACTION_CREATE = 'CREATE'
    ACTION_UPDATE = 'UPDATE'
    ACTION_DELETE = 'DELETE'

    ACTION_CHOICES = [
        (ACTION_CREATE, 'Create'),
        (ACTION_UPDATE, 'Update'),
        (ACTION_DELETE, 'Delete'),
    ]

    actor = models.ForeignKey(
        'accounts.Employee',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    branch = models.ForeignKey(
        'branches.Branch',
        on_delete=models.CASCADE,
    )

    action = models.CharField(max_length=10, choices=ACTION_CHOICES)

    resource_type = models.CharField(max_length=50)

    resource_id = models.PositiveIntegerField(null=True, blank=True)

    description = models.TextField()

    details = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.action} {self.resource_type} #{self.resource_id} by {self.actor}"
