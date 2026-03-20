import pytest

from apps.tenants.models import SubscriptionPlan, Tenant


@pytest.mark.django_db
def test_tenant_model_smoke():
    plan = SubscriptionPlan.objects.create(
        name='Basic',
        tier='basic',
        description='Basic plan',
        price_monthly=10,
        price_yearly=100,
        currency='AED'
    )

    tenant = Tenant.objects.create(
        name='Test Workshop',
        slug='test-workshop',
        email='owner@testworkshop.local',
        subscription_plan=plan,
        status='active'
    )

    assert tenant.subscription_plan == plan
    assert tenant.is_active is True
