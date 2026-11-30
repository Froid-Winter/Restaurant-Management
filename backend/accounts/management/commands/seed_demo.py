from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import Employee
from branches.models import Branch, Table, TableSeat
from inventory.models import InventoryItem, MenuItemRecipe
from menu.models import Menu, MenuItem, MenuSection

DEMO_USERS = [
    ("demo_manager", "manager", "Demo", "Manager"),
    ("demo_waiter", "waiter", "Demo", "Waiter"),
    ("demo_chef", "chef", "Demo", "Chef"),
    ("demo_receptionist", "receptionist", "Demo", "Receptionist"),
]

TABLES = [
    (1, 2),
    (2, 2),
    (3, 4),
    (4, 4),
    (5, 4),
    (6, 6),
    (7, 6),
    (8, 8),
]

MENU = {
    "Starters": [
        ("Spring Rolls", "Crispy vegetable spring rolls", "4.50"),
        ("Chicken Satay", "Grilled skewers with peanut sauce", "5.50"),
    ],
    "Mains": [
        ("Beef Lok Lak", "Stir-fried beef with rice and salad", "9.50"),
        ("Fish Amok", "Traditional Khmer fish curry", "10.00"),
        ("Vegetable Fried Rice", "Rice with seasonal vegetables", "6.00"),
    ],
    "Drinks": [
        ("Iced Tea", "Fresh brewed iced tea", "2.00"),
        ("Fresh Coconut", "Whole fresh coconut", "3.00"),
    ],
}

INVENTORY = [
    ("Beef", "kg", "25.00", "5.00"),
    ("Rice", "kg", "50.00", "10.00"),
    ("Vegetables", "kg", "18.00", "5.00"),
    ("Fish", "kg", "12.00", "3.00"),
    ("Coconut", "pcs", "30.00", "8.00"),
]


class Command(BaseCommand):
    help = "Create demo branches, employees, tables, menu and inventory (idempotent)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--branch",
            help="Branch name to seed. Defaults to the first existing branch.",
        )
        parser.add_argument(
            "--password",
            default="demo1234",
            help="Password for the demo users (default: demo1234).",
        )
        parser.add_argument(
            "--attach-superusers",
            action="store_true",
            help="Link superusers without an Employee profile to this branch as manager.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        branch = self._get_branch(options.get("branch"))
        self.stdout.write(f"Seeding branch: {branch.name}")

        self._seed_tables(branch)
        menu_items = self._seed_menu(branch)
        self._seed_inventory(branch, menu_items)
        self._seed_demo_users(branch, options["password"])

        if options["attach_superusers"]:
            self._attach_superusers(branch)

        self.stdout.write(self.style.SUCCESS("Demo data ready."))
        self.stdout.write(
            "Demo logins: demo_manager / demo_waiter / demo_chef / "
            f"demo_receptionist (password: {options['password']})"
        )

    def _get_branch(self, name):
        if name:
            branch, _ = Branch.objects.get_or_create(
                name=name,
                defaults={
                    "address": "Demo address",
                    "phone": "000-000-000",
                },
            )
            return branch

        branch = Branch.objects.order_by("id").first()
        if branch:
            return branch

        return Branch.objects.create(
            name="Main Branch",
            address="Demo address",
            phone="000-000-000",
        )

    def _seed_tables(self, branch):
        for number, capacity in TABLES:
            table, _ = Table.objects.get_or_create(
                branch=branch,
                table_number=number,
                defaults={"capacity": capacity, "status": "available"},
            )
            for seat_number in range(1, capacity + 1):
                TableSeat.objects.get_or_create(
                    table=table,
                    seat_number=seat_number,
                )

    def _seed_menu(self, branch):
        menu, _ = Menu.objects.get_or_create(
            branch=branch,
            title="Main Menu",
        )
        items = {}
        for section_name, entries in MENU.items():
            section, _ = MenuSection.objects.get_or_create(
                menu=menu,
                name=section_name,
            )
            for name, description, price in entries:
                item, _ = MenuItem.objects.get_or_create(
                    section=section,
                    name=name,
                    defaults={
                        "description": description,
                        "price": Decimal(price),
                        "available": True,
                    },
                )
                items[name] = item
        return items

    def _seed_inventory(self, branch, menu_items):
        inventory = {}
        for name, unit, quantity, threshold in INVENTORY:
            item, _ = InventoryItem.objects.get_or_create(
                branch=branch,
                name=name,
                defaults={
                    "unit": unit,
                    "quantity_on_hand": Decimal(quantity),
                    "low_stock_threshold": Decimal(threshold),
                },
            )
            inventory[name] = item

        if "Beef Lok Lak" in menu_items and "Beef" in inventory:
            MenuItemRecipe.objects.get_or_create(
                menu_item=menu_items["Beef Lok Lak"],
                inventory_item=inventory["Beef"],
                defaults={"quantity_per_serving": Decimal("0.200")},
            )

    def _seed_demo_users(self, branch, password):
        for username, role, first_name, last_name in DEMO_USERS:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": first_name,
                    "last_name": last_name,
                    "email": f"{username}@example.com",
                },
            )
            if created:
                user.set_password(password)
                user.save()
                self.stdout.write(f"  created user {username}")

            Employee.objects.get_or_create(
                user=user,
                defaults={
                    "branch": branch,
                    "role": role,
                    "phone": "000-000-000",
                },
            )

    def _attach_superusers(self, branch):
        for user in User.objects.filter(is_superuser=True):
            employee, created = Employee.objects.get_or_create(
                user=user,
                defaults={"branch": branch, "role": "manager"},
            )
            if created:
                self.stdout.write(
                    self.style.WARNING(
                        f"  linked superuser '{user.username}' as manager "
                        f"of {branch.name}"
                    )
                )
            else:
                self.stdout.write(
                    f"  superuser '{user.username}' already has an employee "
                    f"profile ({employee.role}, {employee.branch.name})"
                )
