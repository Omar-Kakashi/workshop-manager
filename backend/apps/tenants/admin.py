"""
Tenants Admin Configuration
"""
from django.contrib import admin
from .models import Tenant, SubscriptionPlan, TenantBilling, FeatureFlag, SystemConfig


@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ['name', 'tier', 'price_monthly', 'price_yearly', 'max_users', 'is_active']
    list_filter = ['tier', 'is_active']
    search_fields = ['name', 'tier']
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'email', 'subscription_plan', 'status', 'is_active', 'created_at']
    list_filter = ['status', 'is_active', 'subscription_plan', 'country']
    search_fields = ['name', 'slug', 'email', 'business_name']
    readonly_fields = ['id', 'db_name', 'created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'name', 'slug', 'business_name', 'business_registration_number', 'tax_number')
        }),
        ('Contact', {
            'fields': ('email', 'phone', 'website', 'owner_email')
        }),
        ('Address', {
            'fields': ('address_line1', 'address_line2', 'city', 'state', 'postal_code', 'country')
        }),
        ('Settings', {
            'fields': ('timezone', 'currency', 'language')
        }),
        ('Subscription', {
            'fields': ('subscription_plan', 'status', 'is_active', 'trial_ends_at')
        }),
        ('Database', {
            'fields': ('db_name',)
        }),
        ('Branding', {
            'fields': ('logo', 'primary_color', 'secondary_color'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(TenantBilling)
class TenantBillingAdmin(admin.ModelAdmin):
    list_display = ['tenant', 'billing_email', 'status', 'billing_cycle', 'current_period_end']
    list_filter = ['status', 'billing_cycle']
    search_fields = ['tenant__name', 'billing_email', 'stripe_customer_id']
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(FeatureFlag)
class FeatureFlagAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'module', 'available_in_basic', 'available_in_premium', 'available_in_ultimate', 'is_active']
    list_filter = ['module', 'is_active', 'available_in_basic', 'available_in_premium', 'available_in_ultimate']
    search_fields = ['code', 'name', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(SystemConfig)
class SystemConfigAdmin(admin.ModelAdmin):
    list_display = ['key', 'value', 'value_type', 'category', 'is_active']
    list_filter = ['category', 'value_type', 'is_active']
    search_fields = ['key', 'value', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
