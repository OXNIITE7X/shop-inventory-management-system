from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.db.models import Q

class Command(BaseCommand):
    help = 'Create Manager and Cashier groups with permissions'

    def handle(self, *args, **options):
        manager, created = Group.objects.get_or_create(name='Manager')
        cashier, created = Group.objects.get_or_create(name='Cashier')

        cashier_permissions = Permission.objects.filter(
            Q(
                content_type__app_label='inventory',
                codename='view_product'
            ) |
            Q(
                content_type__app_label='sales',
                codename__in=[
                    'view_sale',
                    'add_sale',
                ]
            )
        )
        manager_permissions = Permission.objects.filter(
            Q(
                content_type__app_label='inventory',
                codename__in=[
                    'add_product',
                    'change_product',
                    'view_product',
                    'view_stockmovement'
                ]
            ) |
            Q(
                content_type__app_label='sales',
                codename__in=[
                    'add_sale',
                    'change_sale',
                    'view_sale'
                ]
            )
        )

        manager.permissions.set(manager_permissions)
        cashier.permissions.set(cashier_permissions)

        self.stdout.write(
            self.style.SUCCESS('Manager and Cashier groups created successfully.')
        )