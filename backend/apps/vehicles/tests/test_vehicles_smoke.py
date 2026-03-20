import pytest
from rest_framework.test import APIClient

from apps.users.models import User
from apps.customers.models import Customer
from apps.vehicles.models import Vehicle


@pytest.mark.django_db
def test_vehicles_list_smoke():
    user = User.objects.create_user(
        email='owner_vehicles@test.local',
        password='Test1234!',
        first_name='Test',
        last_name='Owner',
        role='owner',
        is_active=True
    )

    customer = Customer.objects.create(
        first_name='Ahmed',
        last_name='Ali',
        email='ahmed@example.com',
        phone='+971500000002'
    )

    Vehicle.objects.create(
        customer=customer,
        license_plate='UAE-12345',
        vin='TESTVIN1234567890',
        make='Toyota',
        model='Camry',
        year=2021,
        color='White'
    )

    client = APIClient()
    client.force_authenticate(user=user)

    response = client.get('/api/v1/vehicles/vehicles/')
    assert response.status_code == 200
