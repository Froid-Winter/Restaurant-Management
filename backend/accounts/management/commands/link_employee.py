from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError

from accounts.models import Employee
from branches.models import Branch


class Command(BaseCommand):
    help = "Link an existing Django user to a branch with a restaurant role."

    def add_arguments(self, parser):
        parser.add_argument("username", help="Django username to link.")
        parser.add_argument(
            "--branch",
            help="Branch name or ID. Defaults to the first branch.",
        )
        parser.add_argument(
            "--role",
            default="manager",
            choices=[choice[0] for choice in Employee.ROLE_CHOICES],
            help="Employee role (default: manager).",
        )
        parser.add_argument("--phone", default="", help="Optional phone number.")

    def handle(self, *args, **options):
        username = options["username"]
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            raise CommandError(f"No user named '{username}'.")

        if hasattr(user, "employee"):
            employee = user.employee
            self.stdout.write(
                self.style.WARNING(
                    f"'{username}' is already linked as {employee.role} "
                    f"at {employee.branch.name}."
                )
            )
            return

        branch = self._get_branch(options.get("branch"))

        Employee.objects.create(
            user=user,
            branch=branch,
            role=options["role"],
            phone=options["phone"],
        )
        self.stdout.write(
            self.style.SUCCESS(
                f"Linked '{username}' as {options['role']} at {branch.name}."
            )
        )

    def _get_branch(self, value):
        if value:
            if value.isdigit():
                try:
                    return Branch.objects.get(pk=int(value))
                except Branch.DoesNotExist:
                    raise CommandError(f"No branch with ID {value}.")
            try:
                return Branch.objects.get(name__iexact=value)
            except Branch.DoesNotExist:
                raise CommandError(f"No branch named '{value}'.")
            except Branch.MultipleObjectsReturned:
                raise CommandError(
                    f"More than one branch is named '{value}'. Use the branch ID."
                )

        branch = Branch.objects.order_by("id").first()
        if not branch:
            raise CommandError(
                "No branches exist. Create one in the Django admin first."
            )
        return branch
