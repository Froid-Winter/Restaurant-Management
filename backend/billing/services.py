from decimal import Decimal

from django.db import transaction

from billing.models import Bill, BillItem
from orders.models import MealItem


def sync_bill_for_order(order, create_if_empty=False):
    """Create or update an unpaid Bill and its BillItems from an order's MealItems.

    Returns the Bill if created/updated (or existing paid bill), or None if the
    order has no meal items and ``create_if_empty`` is False.
    """
    existing_bill = Bill.objects.filter(order=order).first()
    if existing_bill and existing_bill.paid:
        return existing_bill

    meal_items = (
        MealItem.objects.filter(meal__order=order)
        .select_related("menu_item")
    )

    aggregated = {}
    for meal_item in meal_items:
        menu_item = meal_item.menu_item
        if menu_item.id not in aggregated:
            aggregated[menu_item.id] = {
                "menu_item": menu_item,
                "quantity": 0,
                "subtotal": Decimal("0.00"),
            }
        aggregated[menu_item.id]["quantity"] += meal_item.quantity
        aggregated[menu_item.id]["subtotal"] += menu_item.price * meal_item.quantity

    if not aggregated and not create_if_empty and existing_bill is None:
        return None

    total_amount = sum(
        (entry["subtotal"] for entry in aggregated.values()),
        Decimal("0.00"),
    )

    with transaction.atomic():
        if existing_bill is None:
            bill = Bill.objects.create(order=order, total_amount=total_amount)
        else:
            bill = Bill.objects.select_for_update().get(pk=existing_bill.pk)
            if bill.paid:
                return bill
            bill.total_amount = total_amount
            bill.save(update_fields=["total_amount"])
            bill.items.all().delete()

        BillItem.objects.bulk_create(
            [
                BillItem(
                    bill=bill,
                    menu_item=entry["menu_item"],
                    quantity=entry["quantity"],
                    subtotal=entry["subtotal"],
                )
                for entry in aggregated.values()
            ]
        )

    return bill
