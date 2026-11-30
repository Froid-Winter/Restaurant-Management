from django.contrib import admin

from audit.models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = [
        'created_at', 'action', 'resource_type', 'resource_id',
        'actor', 'branch', 'description'
    ]
    list_filter = ['action', 'resource_type', 'branch']
    search_fields = ['description', 'resource_type']
    readonly_fields = [
        'actor', 'branch', 'action', 'resource_type',
        'resource_id', 'description', 'details', 'created_at'
    ]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
