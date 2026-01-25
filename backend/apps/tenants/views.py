"""
Tenants Views
"""
from rest_framework import viewsets, generics, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from django.utils import timezone
from datetime import timedelta

from .models import Tenant, SubscriptionPlan, TenantBilling, FeatureFlag
from .serializers import (
    TenantSerializer,
    TenantRegistrationSerializer,
    SubscriptionPlanSerializer,
    TenantBillingSerializer,
    FeatureFlagSerializer,
)
from .services import TenantService


class SubscriptionPlanViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing subscription plans.
    Public access - no authentication required.
    """
    queryset = SubscriptionPlan.objects.filter(is_active=True)
    serializer_class = SubscriptionPlanSerializer
    permission_classes = [AllowAny]


class TenantRegistrationView(generics.CreateAPIView):
    """
    Register a new tenant (workshop).
    Creates tenant, database, and owner user.
    """
    serializer_class = TenantRegistrationSerializer
    permission_classes = [AllowAny]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Use service to create tenant
        tenant_service = TenantService()
        result = tenant_service.register_tenant(serializer.validated_data)
        
        return Response({
            'success': True,
            'message': 'Workshop registered successfully',
            'data': {
                'tenant': TenantSerializer(result['tenant']).data,
                'access_token': result['access_token'],
                'refresh_token': result['refresh_token'],
            }
        }, status=status.HTTP_201_CREATED)


class TenantViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing tenants.
    Admin access only for list/create.
    Tenant owners can view/update their own tenant.
    """
    serializer_class = TenantSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:
            return Tenant.objects.all()
        # Return only the user's tenant
        if hasattr(user, 'tenant'):
            return Tenant.objects.filter(id=user.tenant.id)
        return Tenant.objects.none()
    
    def get_permissions(self):
        if self.action in ['list', 'create', 'destroy']:
            return [IsAdminUser()]
        return [IsAuthenticated()]
    
    @action(detail=True, methods=['get'])
    def features(self, request, pk=None):
        """Get available features for the tenant based on subscription tier."""
        tenant = self.get_object()
        if not tenant.subscription_plan:
            return Response({
                'success': True,
                'data': []
            })
        
        tier = tenant.subscription_plan.tier
        features = FeatureFlag.objects.filter(is_active=True)
        
        available_features = []
        for feature in features:
            if feature.is_available_for_tier(tier):
                available_features.append(FeatureFlagSerializer(feature).data)
        
        return Response({
            'success': True,
            'data': available_features
        })
    
    @action(detail=True, methods=['get'])
    def billing(self, request, pk=None):
        """Get billing information for the tenant."""
        tenant = self.get_object()
        try:
            billing = tenant.billing
            return Response({
                'success': True,
                'data': TenantBillingSerializer(billing).data
            })
        except TenantBilling.DoesNotExist:
            return Response({
                'success': False,
                'error': {
                    'code': 'BILLING_NOT_FOUND',
                    'message': 'Billing information not configured'
                }
            }, status=status.HTTP_404_NOT_FOUND)


class FeatureFlagViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing feature flags.
    Admin access only.
    """
    queryset = FeatureFlag.objects.filter(is_active=True)
    serializer_class = FeatureFlagSerializer
    permission_classes = [IsAdminUser]
