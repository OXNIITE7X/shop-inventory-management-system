import pytest

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

from inventory.models import Category, Product

User = get_user_model()

@pytest.fixture
def manager(db):
    group, created = Group.objects.get_or_create(
        name='Manager'
    )

    user = User.objects.create_user(
        username='manager',
        password='password123'
    )

    user.groups.add(group)

    return user

@pytest.fixture
def cashier(db):
    group, created = Group.objects.get_or_create(
        name='Cashier'
    )

    user = User.objects.create_user(
        username='cashier',
        password='password123'
    )

    user.groups.add(group)

    return user

@pytest.fixture
def category(db):
    return Category.objects.create(
        name='Beverages'
    )

@pytest.fixture
def product(db, category):
    return Product.objects.create(
        name='Milo',
        category=category,
        unit_price=1000,
        quantity=10,
        reorder_level=5
    )

@pytest.fixture
def unassigned_user(db):
    return User.objects.create_user(
        username='unassigned',
        password='password123'
    )