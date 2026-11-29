from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group

from accounts.roles import MANAGER, CASHIER


class Command(BaseCommand):
    help = 'Create Manager and Cashier groups'

    def handle(self, *args, **options):
        Group.objects.get_or_create(name=MANAGER)
        Group.objects.get_or_create(name=CASHIER)

        self.stdout.write(
            self.style.SUCCESS(
                'Manager and Cashier groups created successfully.'
            )
        )