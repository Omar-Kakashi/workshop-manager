"""
Tenants Serializers
"""
from rest_framework import serializers
from .models import (
    Tenant, SubscriptionPlan, TenantBilling, FeatureFlag,
    WorkshopProfile, RegionalSettings
)


class SubscriptionPlanSerializer(serializers.ModelSerializer):
    """Serializer for subscription plans."""
    
    class Meta:
        model = SubscriptionPlan
        fields = [
            'id', 'name', 'tier', 'description',
            'price_monthly', 'price_yearly', 'currency',
            'max_users', 'max_vehicles_per_month', 'max_storage_gb',
            'features', 'is_active'
        ]
        read_only_fields = ['id']


class TenantSerializer(serializers.ModelSerializer):
    """Serializer for tenant details."""
    subscription_plan = SubscriptionPlanSerializer(read_only=True)
    subscription_plan_id = serializers.UUIDField(write_only=True, required=False)
    is_trial = serializers.ReadOnlyField()
    
    class Meta:
        model = Tenant
        fields = [
            'id', 'name', 'slug', 'business_name', 'business_registration_number', 'tax_number',
            'email', 'phone', 'website',
            'address_line1', 'address_line2', 'city', 'state', 'postal_code', 'country',
            'timezone', 'currency', 'language',
            'subscription_plan', 'subscription_plan_id',
            'status', 'is_active', 'is_trial',
            'logo', 'primary_color', 'secondary_color',
            'created_at', 'trial_ends_at'
        ]
        read_only_fields = ['id', 'slug', 'db_name', 'status', 'created_at']
    
    def create(self, validated_data):
        plan_id = validated_data.pop('subscription_plan_id', None)
        if plan_id:
            validated_data['subscription_plan'] = SubscriptionPlan.objects.get(id=plan_id)
        return super().create(validated_data)


class TenantRegistrationSerializer(serializers.Serializer):
    """Serializer for tenant registration."""
    
    # Workshop info
    name = serializers.CharField(max_length=200)
    business_name = serializers.CharField(max_length=200, required=False, allow_blank=True)
    
    # Owner info
    owner_email = serializers.EmailField()
    owner_password = serializers.CharField(min_length=8, write_only=True)
    owner_first_name = serializers.CharField(max_length=100)
    owner_last_name = serializers.CharField(max_length=100)
    
    # Contact
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True)
    
    # Location
    country = serializers.CharField(max_length=100, default='AE')
    timezone = serializers.CharField(max_length=50, default='Asia/Dubai')
    currency = serializers.CharField(max_length=3, default='AED')
    language = serializers.CharField(max_length=5, default='en')
    
    # Plan
    subscription_plan_id = serializers.UUIDField(required=False)
    
    def validate_owner_email(self, value):
        """Check if email is already registered as a tenant owner."""
        if Tenant.objects.filter(owner_email=value).exists():
            raise serializers.ValidationError("A workshop with this email already exists.")
        return value


class TenantBillingSerializer(serializers.ModelSerializer):
    """Serializer for tenant billing."""
    
    class Meta:
        model = TenantBilling
        fields = [
            'id', 'billing_email', 'billing_name', 'billing_address',
            'payment_method_type', 'payment_method_last4',
            'status', 'billing_cycle',
            'current_period_start', 'current_period_end'
        ]
        read_only_fields = ['id', 'stripe_customer_id', 'stripe_subscription_id']


class FeatureFlagSerializer(serializers.ModelSerializer):
    """Serializer for feature flags."""
    
    class Meta:
        model = FeatureFlag
        fields = [
            'id', 'code', 'name', 'description', 'module',
            'available_in_basic', 'available_in_premium', 'available_in_ultimate',
            'is_active'
        ]
        read_only_fields = ['id']


class WorkshopProfileSerializer(serializers.ModelSerializer):
    """Serializer for workshop profile and tier management."""
    
    tier_display = serializers.CharField(source='get_workshop_tier_display', read_only=True)
    org_type_display = serializers.CharField(source='get_organization_type_display', read_only=True)
    can_use_groups = serializers.SerializerMethodField()
    can_use_gantt = serializers.SerializerMethodField()
    tier_info = serializers.SerializerMethodField()
    
    class Meta:
        model = WorkshopProfile
        fields = [
            'id', 'tenant',
            'workshop_tier', 'tier_display', 'tier_override',
            'technician_count', 'bay_count', 'advisor_count',
            'organization_type', 'org_type_display',
            'uses_dispatcher', 'uses_foreman', 'uses_group_leaders',
            'uses_production_objectives', 'uses_team_pay',
            'enable_qc_workflow', 'enable_inspections',
            'enable_appointments', 'enable_gantt',
            'can_use_groups', 'can_use_gantt', 'tier_info',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'tenant', 'tier_display', 'org_type_display',
            'can_use_groups', 'can_use_gantt', 'tier_info',
            'created_at', 'updated_at'
        ]
    
    def get_can_use_groups(self, obj):
        """Check if tier supports production groups."""
        return obj.workshop_tier in ['large', 'enterprise']
    
    def get_can_use_gantt(self, obj):
        """Check if tier supports Gantt dashboard."""
        return obj.workshop_tier in ['medium', 'large', 'enterprise']
    
    def get_tier_info(self, obj):
        """Get detailed tier information."""
        from core.services import TierService
        return TierService.get_tier_info(obj.workshop_tier)


class RegionalSettingsSerializer(serializers.ModelSerializer):
    """Serializer for regional settings."""
    
    class Meta:
        model = RegionalSettings
        fields = [
            'id', 'tenant',
            'country_code', 'city', 'timezone',
            'currency_code', 'vat_rate', 'vat_registration_number', 'vat_registration_date',
            'work_week_start', 'work_week_end', 'weekend_days',
            'work_start_time', 'work_end_time', 'break_start_time', 'break_end_time',
            'primary_language', 'secondary_language', 'rtl_enabled',
            'date_format', 'time_format', 'show_hijri_date', 'use_arabic_numerals',
            'available_titles',
            'invoice_language', 'show_amount_in_words', 'show_qr_code',
            'ramadan_mode_enabled',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'tenant', 'created_at', 'updated_at']

