from rest_framework.permissions import BasePermission


class HasEmployee(BasePermission):
    """Allow access only to authenticated users linked to an Employee record.

    Without this, views that access ``request.user.employee`` raise
    ``RelatedObjectDoesNotExist`` and return HTTP 500. Returning False here
    turns that into a clear, expected HTTP 403 instead.
    """

    message = (
        "No employee profile is linked to this account. "
        "Ask a manager to assign you to a branch, or use the Django admin."
    )

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and hasattr(user, "employee")
        )


class _RolePermission(BasePermission):
    role = None
    message = "You do not have permission to perform this action."

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and hasattr(user, "employee")
            and user.employee.role == self.role
        )


class IsManager(_RolePermission):
    role = "manager"


class IsWaiter(_RolePermission):
    role = "waiter"


class IsChef(_RolePermission):
    role = "chef"


class IsReceptionist(_RolePermission):
    role = "receptionist"
