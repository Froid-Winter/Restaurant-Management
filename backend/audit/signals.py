from django.db.models.signals import post_save
from django.dispatch import receiver

from accounts.models import Employee
from reservations.models import Reservation
from orders.models import Order
from billing.models import Payment
from audit.models import AuditLog
from audit.middleware import get_current_user


def log(action, resource_type, resource_id, description, details=None, branch=None):
    user = get_current_user()
    actor = getattr(user, 'employee', None) if user and user.is_authenticated else None
    branch = branch or (actor.branch if actor else None)
    if not branch:
        return

    AuditLog.objects.create(
        actor=actor,
        branch=branch,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        description=description,
        details=details or {},
    )


@receiver(post_save, sender=Employee)
def log_employee_save(sender, instance, created, **kwargs):
    if created:
        branch = getattr(instance, 'branch', None)
        log(
            AuditLog.ACTION_CREATE,
            'Employee',
            instance.id,
            f"Employee '{instance.user.username}' added as {instance.role}",
            branch=branch,
        )


@receiver(post_save, sender=Reservation)
def log_reservation_save(sender, instance, created, **kwargs):
    if created:
        log(
            AuditLog.ACTION_CREATE,
            'Reservation',
            instance.id,
            f"Reservation created for {instance.customer.full_name} "
            f"at table #{instance.table.table_number}",
            branch=instance.table.branch,
        )
    else:
        log(
            AuditLog.ACTION_UPDATE,
            'Reservation',
            instance.id,
            f"Reservation #{instance.id} status changed to '{instance.status}'",
            details={
                'status': instance.status,
                'customer': instance.customer.full_name,
                'table': instance.table.table_number,
            },
            branch=instance.table.branch,
        )


@receiver(post_save, sender=Order)
def log_order_save(sender, instance, created, **kwargs):
    if created:
        log(
            AuditLog.ACTION_CREATE,
            'Order',
            instance.id,
            f"Order created for table #{instance.table.table_number}",
            branch=instance.table.branch,
        )
    else:
        log(
            AuditLog.ACTION_UPDATE,
            'Order',
            instance.id,
            f"Order #{instance.id} status changed to '{instance.status}'",
            details={
                'status': instance.status,
                'table': instance.table.table_number,
            },
            branch=instance.table.branch,
        )


@receiver(post_save, sender=Payment)
def log_payment_save(sender, instance, created, **kwargs):
    if created:
        log(
            AuditLog.ACTION_CREATE,
            'Payment',
            instance.id,
            f"Payment of ${instance.amount} received via {instance.method} "
            f"for bill #{instance.bill.id}",
            details={
                'amount': float(instance.amount),
                'method': instance.method,
                'bill_id': instance.bill.id,
            },
            branch=instance.bill.order.table.branch,
        )
