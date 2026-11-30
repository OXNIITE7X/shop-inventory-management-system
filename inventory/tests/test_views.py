from django.urls import reverse

def test_cashier_cannot_archive_product(client, cashier, product):
    client.force_login(cashier)

    response = client.post(
        reverse("inventory:product_archive", args=[product.pk])
    )

    product.refresh_from_db()

    assert response.status_code == 403
    assert product.is_active

def test_anonymous_user_is_redirected_to_login(client, db):
    response = client.get(
        reverse("inventory:product_list")
    )

    assert response.status_code == 302
    assert response.url.startswith(reverse("login"))

def test_manager_can_archive_product(client, manager, product):
    client.force_login(manager)

    response = client.post(
        reverse("inventory:product_archive", args=[product.pk])
    )

    product.refresh_from_db()

    assert response.status_code == 302
    assert not product.is_active

def test_user_without_a_role_cannot_view_products(client, unassigned_user):
    client.force_login(unassigned_user)

    response = client.get(
        reverse("inventory:product_list")
    )

    assert response.status_code == 403
    