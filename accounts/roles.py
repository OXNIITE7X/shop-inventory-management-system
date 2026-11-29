from django.contrib.auth.models import Group

MANAGER = "Manager"
CASHIER = "Cashier"


def is_manager(user):
    return user.is_authenticated and user.groups.filter(name=MANAGER).exists()


def is_cashier(user):
    return user.is_authenticated and user.groups.filter(name=CASHIER).exists()


def is_staff_member(user):
    return is_manager(user) or is_cashier(user)