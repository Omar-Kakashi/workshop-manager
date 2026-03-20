import pytest
from rest_framework.test import APIClient

from apps.users.models import User
from apps.customers.models import Customer


@pytest.mark.django_db
def test_customers_list_smoke():
    user = User.objects.create_user(
        email='owner_customers@test.local',
        password='Test1234!',
        first_name='Test',
        last_name='Owner',
        role='owner',
        is_active=True
    )

    Customer.objects.create(
        first_name='Sara',
        last_name='Hassan',
        email='sara@example.com',
        phone='+971500000001'
    )

    client = APIClient()
    client.force_authenticate(user=user)

    response = client.get('/api/v1/customers/customers/')
    assert response.status_code == 200
