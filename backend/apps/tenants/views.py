"""
Tenants Views
"""
from rest_framework import viewsets, generics, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from django.utils import timezone
from datetime import timedelta

from .models import Tenant, SubscriptionPlan, TenantBilling, FeatureFlag, WorkshopProfile, RegionalSettings
from .serializers import (
    TenantSerializer,
    TenantRegistrationSerializer,
    SubscriptionPlanSerializer,
    TenantBillingSerializer,
    FeatureFlagSerializer,
    WorkshopProfileSerializer,
    RegionalSettingsSerializer,
)
from .services import TenantService
from core.services.tier_service import TierService
from core.services.feature_service import FeatureService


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


# ============================================================
# WORKSHOP TIER MANAGEMENT
# ============================================================

class WorkshopProfileViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing workshop tier profiles.
    Owners and managers can view/update their workshop tier.
    """
    queryset = WorkshopProfile.objects.all()
    serializer_class = WorkshopProfileSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter profiles by user's tenant."""
        user = self.request.user
        if user.is_superuser:
            return WorkshopProfile.objects.all()
        if hasattr(user, 'tenant'):
            return WorkshopProfile.objects.filter(tenant=user.tenant)
        return WorkshopProfile.objects.none()
    
    def get_object(self):
        """Get the workshop profile for the user's tenant."""
        user = self.request.user
        if not hasattr(user, 'tenant'):
            from rest_framework.exceptions import NotFound
            raise NotFound("No tenant associated with user")
        
        profile, _ = WorkshopProfile.objects.get_or_create(tenant=user.tenant)
        return profile
    
    @action(detail=False, methods=['get'])
    def current(self, request):
        """Get current workshop profile for authenticated user."""
        if not hasattr(request.user, 'tenant'):
            return Response({
                'success': False,
                'error': 'No tenant associated with user'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        profile, _ = WorkshopProfile.objects.get_or_create(tenant=request.user.tenant)
        serializer = self.get_serializer(profile)
        return Response({'success': True, 'data': serializer.data})
    
    @action(detail=False, methods=['post'])
    def recalculate_tier(self, request):
        """Manually recalculate tier based on current user/bay counts."""
        if not hasattr(request.user, 'tenant'):
            return Response({
                'success': False,
                'error': 'No tenant associated with user'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        profile, _ = WorkshopProfile.objects.get_or_create(tenant=request.user.tenant)
        old_tier = profile.workshop_tier
        
        # Recalculate tier
        tier_service = TierService()
        tier_service.detect_and_update_tier(request.user.tenant)
        profile.refresh_from_db()
        
        tier_changed = old_tier != profile.workshop_tier
        
        serializer = self.get_serializer(profile)
        return Response({
            'success': True,
            'tier_changed': tier_changed,
            'old_tier': old_tier,
            'new_tier': profile.workshop_tier,
            'data': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def features(self, request):
        """Get all enabled features for the workshop tier."""
        if not hasattr(request.user, 'tenant'):
            return Response({
                'success': False,
                'error': 'No tenant associated with user'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        profile, _ = WorkshopProfile.objects.get_or_create(tenant=request.user.tenant)
        feature_service = FeatureService()
        enabled_features = feature_service.get_enabled_features(profile.workshop_tier)
        
        return Response({
            'success': True,
            'tier': profile.workshop_tier,
            'features': enabled_features,
            'feature_count': len(enabled_features)
        })
    
    @action(detail=False, methods=['get'])
    def tier_info(self, request):
        """Get detailed tier information including feature requirements."""
        if not hasattr(request.user, 'tenant'):
            return Response({
                'success': False,
                'error': 'No tenant associated with user'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        tier_service = TierService()
        tier_info = tier_service.get_tier_info(request.user.tenant)
        
        return Response({
            'success': True,
            'data': tier_info
        })


class RegionalSettingsViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing regional settings.
    Owners and managers can configure regional/local settings.
    """
    queryset = RegionalSettings.objects.all()
    serializer_class = RegionalSettingsSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter settings by user's tenant."""
        user = self.request.user
        if user.is_superuser:
            return RegionalSettings.objects.all()
        if hasattr(user, 'tenant'):
            return RegionalSettings.objects.filter(tenant=user.tenant)
        return RegionalSettings.objects.none()
    
    def get_object(self):
        """Get the regional settings for the user's tenant."""
        user = self.request.user
        if not hasattr(user, 'tenant'):
            from rest_framework.exceptions import NotFound
            raise NotFound("No tenant associated with user")
        
        settings_obj, _ = RegionalSettings.objects.get_or_create(tenant=user.tenant)
        return settings_obj
    
    @action(detail=False, methods=['get'])
    def current(self, request):
        """Get regional settings for authenticated user's tenant."""
        if not hasattr(request.user, 'tenant'):
            return Response({
                'success': False,
                'error': 'No tenant associated with user'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        settings_obj, _ = RegionalSettings.objects.get_or_create(tenant=request.user.tenant)
        serializer = self.get_serializer(settings_obj)
        return Response({'success': True, 'data': serializer.data})
    
    @action(detail=False, methods=['get'])
    def supported_regions(self, request):
        """Get list of supported regions and their configurations."""
        regions = {
            'UAE': {'country_code': 'AE', 'currency': 'AED', 'vat_rate': 0.05, 'weekend': ['Friday', 'Saturday']},
            'Saudi Arabia': {'country_code': 'SA', 'currency': 'SAR', 'vat_rate': 0.15, 'weekend': ['Friday', 'Saturday']},
            'Qatar': {'country_code': 'QA', 'currency': 'QAR', 'vat_rate': 0.0, 'weekend': ['Friday', 'Saturday']},
            'Bahrain': {'country_code': 'BH', 'currency': 'BHD', 'vat_rate': 0.0, 'weekend': ['Friday', 'Saturday']},
            'Kuwait': {'country_code': 'KW', 'currency': 'KWD', 'vat_rate': 0.0, 'weekend': ['Friday', 'Saturday']},
            'Oman': {'country_code': 'OM', 'currency': 'OMR', 'vat_rate': 0.0, 'weekend': ['Friday', 'Saturday']},
            'Egypt': {'country_code': 'EG', 'currency': 'EGP', 'vat_rate': 0.14, 'weekend': ['Friday', 'Saturday']},
        }
        return Response({
            'success': True,
            'regions': regions
        })
