import pytest
from decimal import Decimal
from rest_framework.test import APIClient

from apps.users.models import User
from apps.customers.models import Customer
from apps.vehicles.models import Vehicle
from apps.operations.models import ServiceCategory, ServiceType, JobCard


@pytest.mark.django_db
def test_operations_jobs_list_smoke():
    user = User.objects.create_user(
        email='owner_ops@test.local',
        password='Test1234!',
        first_name='Test',
        last_name='Owner',
        role='owner',
        is_active=True
    )

    category = ServiceCategory.objects.create(
        name='General Service',
        name_ar='',
        code='GEN',
        description='General maintenance'
    )
    service_type = ServiceType.objects.create(
        category=category,
        name='Oil Change',
        description='Engine oil change',
        default_hours=Decimal('1.00')
    )

    customer = Customer.objects.create(
        first_name='Mona',
        last_name='Saleh',
        email='mona@example.com',
        phone='+971500000003'
    )

    vehicle = Vehicle.objects.create(
        customer=customer,
        license_plate='UAE-54321',
        vin='TESTVIN0987654321',
        make='Honda',
        model='Civic',
        year=2020,
        color='Blue'
    )

    JobCard.objects.create(
        vehicle=vehicle,
        customer=customer,
        status='pending',
        priority='medium',
        service_category=category,
        service_type=service_type,
        customer_request='Routine service',
        estimated_hours=Decimal('2.00'),
        created_by=user
    )

    client = APIClient()
    client.force_authenticate(user=user)

    response = client.get('/api/v1/operations/jobs/')
    assert response.status_code == 200

    response = client.get('/api/v1/operations/service-categories/')
    assert response.status_code == 200
