import pytest
from decimal import Decimal
from django.urls import reverse
from rest_framework.test import APIClient

from sales.models import Sale
from inventory.models import StockMovement


@pytest.fixture
def api_client():
    return APIClient()


@pytest.mark.django_db
def test_anonymous_user_cannot_view_sales(api_client):
    response = api_client.get(reverse('sale-list'))

    assert response.status_code == 401


@pytest.mark.django_db
def test_cashier_can_view_sales(api_client, cashier, product):
    api_client.force_authenticate(user=cashier)

    response = api_client.get(reverse('sale-list'))

    assert response.status_code == 200


@pytest.mark.django_db
def test_cashier_can_record_sale(api_client, cashier, product):
    api_client.force_authenticate(user=cashier)

    response = api_client.post(
        reverse('sale-list'),
        {
            'product': product.pk,
            'quantity': 2
        },
        format='json'
    )

    product.refresh_from_db()

    assert response.status_code == 201
    assert product.quantity == 8
    assert Sale.objects.count() == 1

    sale = Sale.objects.get()

    assert sale.quantity == 2
    assert sale.unit_price == Decimal('1000.00')
    assert sale.total == Decimal('2000.00')


@pytest.mark.django_db
def test_overselling_returns_400(api_client, cashier, product):
    api_client.force_authenticate(user=cashier)

    response = api_client.post(
        reverse('sale-list'),
        {
            'product': product.pk,
            'quantity': 20
        },
        format='json'
    )

    product.refresh_from_db()

    assert response.status_code == 400
    assert product.quantity == 10
    assert Sale.objects.count() == 0
    assert StockMovement.objects.filter(
        product=product,
        reason=StockMovement.REASON_SALE
    ).count() == 0


@pytest.mark.django_db
def test_cashier_cannot_cancel_sale(
    api_client, cashier, product
):
    sale = Sale.objects.create(
        product=product,
        quantity=2,
        unit_price=product.unit_price,
        created_by=cashier
    )

    api_client.force_authenticate(user=cashier)

    response = api_client.post(
        reverse('sale-cancel', args=[sale.pk])
    )

    sale.refresh_from_db()

    assert response.status_code == 403
    assert sale.status == Sale.STATUS_COMPLETED


@pytest.mark.django_db
def test_manager_can_cancel_sale(
    api_client, manager, cashier, product
):
    sale = Sale.objects.create(
        product=product,
        quantity=2,
        unit_price=product.unit_price,
        created_by=cashier
    )

    api_client.force_authenticate(user=manager)

    response = api_client.post(
        reverse('sale-cancel', args=[sale.pk])
    )

    sale.refresh_from_db()

    assert response.status_code == 200
    assert sale.status == Sale.STATUS_CANCELLED
    assert sale.cancelled_by == manager


@pytest.mark.django_db
def test_duplicate_sale_cancellation_returns_409(
    api_client, manager, cashier, product
):
    sale = Sale.objects.create(
        product=product,
        quantity=2,
        unit_price=product.unit_price,
        created_by=cashier
    )

    api_client.force_authenticate(user=manager)

    first_response = api_client.post(
        reverse('sale-cancel', args=[sale.pk])
    )

    second_response = api_client.post(
        reverse('sale-cancel', args=[sale.pk])
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 409