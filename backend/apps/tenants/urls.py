"""
Tenants URLs
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    TenantViewSet,
    SubscriptionPlanViewSet,
    TenantRegistrationView,
    FeatureFlagViewSet,
)

router = DefaultRouter()
router.register(r'workshops', TenantViewSet, basename='tenant')
router.register(r'plans', SubscriptionPlanViewSet, basename='subscription-plan')
router.register(r'features', FeatureFlagViewSet, basename='feature-flag')

urlpatterns = [
    path('register/', TenantRegistrationView.as_view(), name='tenant-register'),
    path('', include(router.urls)),
]
