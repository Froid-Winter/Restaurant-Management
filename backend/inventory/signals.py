from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from audit.middleware import get_current_user
from inventory.models import InventoryItem, InventoryTransaction, MenuItemRecipe
from orders.models import MealItem


@receiver(post_save, sender=MealItem)
def reduce_inventory_on_meal_item(sender, instance, created, **kwargs):
    if not created:
        return

    recipes = MenuItemRecipe.objects.filter(
        menu_item=instance.menu_item,
        inventory_item__branch=instance.meal.order.table.branch,
    ).select_related('inventory_item')

    if not recipes.exists():
        return

    user = get_current_user()
    actor = getattr(user, 'employee', None) if user and user.is_authenticated else None

    with transaction.atomic():
        for recipe in recipes:
            item = InventoryItem.objects.select_for_update().get(
                pk=recipe.inventory_item_id
            )
            reduction = recipe.quantity_per_serving * instance.quantity

            InventoryTransaction.objects.create(
                inventory_item=item,
                transaction_type='OUT',
                quantity=reduction,
                reference_type='consumption',
                reference_id=instance.id,
                notes=f"Consumed for {instance.menu_item.name} (Order #{instance.meal.order.id})",
                created_by=actor,
            )

            item.quantity_on_hand -= reduction
            item.save(update_fields=['quantity_on_hand'])
