import pytest
from decimal import Decimal
from rest_framework.test import APIClient

from apps.users.models import User
from apps.inventory.models import PartCategory, Supplier, Warehouse, Part, Stock


@pytest.mark.django_db
def test_inventory_list_smoke():
    user = User.objects.create_user(
        email='owner_inventory@test.local',
        password='Test1234!',
        first_name='Test',
        last_name='Owner',
        role='owner',
        is_active=True
    )

    category = PartCategory.objects.create(name='Brakes', description='Brake parts')
    supplier = Supplier.objects.create(
        name='Auto Supplier',
        code='SUP-001',
        email='supplier@example.com',
        phone='+971500000004'
    )
    warehouse = Warehouse.objects.create(
        name='Main Warehouse',
        code='WH-1',
        is_main=True
    )

    part = Part.objects.create(
        part_number='BRK-0001',
        name='Brake Pad',
        description='Front brake pad',
        category=category,
        cost_price=Decimal('25.00'),
        selling_price=Decimal('50.00'),
        markup_percentage=Decimal('100.00'),
        minimum_stock_level=Decimal('5'),
        reorder_quantity=Decimal('10'),
        default_supplier=supplier
    )

    Stock.objects.create(
        part=part,
        warehouse=warehouse,
        quantity_on_hand=Decimal('20'),
        quantity_reserved=Decimal('0'),
        quantity_on_order=Decimal('0')
    )

    client = APIClient()
    client.force_authenticate(user=user)

    response = client.get('/api/v1/inventory/parts/')
    assert response.status_code == 200

    response = client.get('/api/v1/inventory/stock/')
    assert response.status_code == 200
