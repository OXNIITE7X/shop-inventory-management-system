import pytest
from django.urls import reverse
from rest_framework.test import APIClient


@pytest.fixture
def api_client():
    return APIClient()


def test_anonymous_user_cannot_view_products(api_client):
    response = api_client.get(
        reverse('product-list')
    )

    assert response.status_code == 401


def test_cashier_can_view_products(api_client, cashier, product):
    api_client.force_authenticate(user=cashier)

    response = api_client.get(
        reverse('product-list')
    )

    assert response.status_code == 200
    assert len(response.data['results']) == 1
    assert response.data['results'][0]['name'] == 'Milo'


def test_cashier_cannot_archive_product(api_client, cashier, product):
    api_client.force_authenticate(user=cashier)

    response = api_client.post(
        f'/api/products/{product.pk}/archive/'
    )

    product.refresh_from_db()

    assert response.status_code == 403
    assert product.is_active is True


def test_manager_can_archive_product(api_client, manager, product):
    api_client.force_authenticate(user=manager)

    response = api_client.post(
        f'/api/products/{product.pk}/archive/'
    )

    product.refresh_from_db()

    assert response.status_code == 200
    assert product.is_active is False


def test_manager_can_view_product_movements(
    api_client, manager, product
):
    api_client.force_authenticate(user=manager)

    response = api_client.get(
        reverse('product-movements', args=[product.pk])
    )

    assert response.status_code == 200
    assert isinstance(response.data, list)


def test_cashier_cannot_create_product(api_client, cashier, category):
    api_client.force_authenticate(user=cashier)

    response = api_client.post(
        reverse('product-list'),
        {
            'name': 'Rice',
            'category': category.pk,
            'unit_price': '1500.00',
            'quantity': 10,
            'reorder_level': 5,
        },
        format='json'
    )

    assert response.status_code == 403