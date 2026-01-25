"""
Tenants Models

Master database models for multi-tenant SaaS:
- Tenant (Workshop registration)
- SubscriptionPlan (Basic, Premium, Ultimate)
- TenantBilling (Stripe subscription)
- FeatureFlag (Per-plan features)
- SystemConfig (Global settings)
"""
import uuid
from django.db import models
from django.utils import timezone


class SubscriptionPlan(models.Model):
    """
    Subscription plans for workshops.
    Basic, Premium, Ultimate tiers.
    """
    PLAN_TIERS = [
        ('basic', 'Basic'),
        ('premium', 'Premium'),
        ('ultimate', 'Ultimate'),
    ]
    
    BILLING_CYCLES = [
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    tier = models.CharField(max_length=20, choices=PLAN_TIERS, unique=True)
    description = models.TextField(blank=True)
    
    # Pricing
    price_monthly = models.DecimalField(max_digits=10, decimal_places=2)
    price_yearly = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    
    # Limits
    max_users = models.IntegerField(default=5)
    max_vehicles_per_month = models.IntegerField(default=100)
    max_storage_gb = models.IntegerField(default=5)
    
    # Features (stored as JSON for flexibility)
    features = models.JSONField(default=dict, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Stripe
    stripe_price_id_monthly = models.CharField(max_length=100, blank=True)
    stripe_price_id_yearly = models.CharField(max_length=100, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'subscription_plans'
        ordering = ['price_monthly']
    
    def __str__(self):
        return f"{self.name} ({self.tier})"


class Tenant(models.Model):
    """
    Workshop tenant registration.
    Each tenant has their own database.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending Setup'),
        ('active', 'Active'),
        ('suspended', 'Suspended'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Workshop Information
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=100, unique=True)
    business_name = models.CharField(max_length=200, blank=True)
    business_registration_number = models.CharField(max_length=100, blank=True)
    tax_number = models.CharField(max_length=100, blank=True)
    
    # Contact Information
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)
    
    # Address
    address_line1 = models.CharField(max_length=255, blank=True)
    address_line2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, default='AE')
    
    # Settings
    timezone = models.CharField(max_length=50, default='Asia/Dubai')
    currency = models.CharField(max_length=3, default='AED')
    language = models.CharField(max_length=5, default='en')
    
    # Subscription
    subscription_plan = models.ForeignKey(
        SubscriptionPlan,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='tenants'
    )
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    is_active = models.BooleanField(default=True)
    
    # Database
    db_name = models.CharField(max_length=100, unique=True)
    
    # Branding (white-label)
    logo = models.URLField(blank=True)
    primary_color = models.CharField(max_length=7, default='#3B82F6')
    secondary_color = models.CharField(max_length=7, default='#1E40AF')
    
    # Owner (stored as email, linked after user creation)
    owner_email = models.EmailField()
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    trial_ends_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'tenants'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        # Generate database name from slug
        if not self.db_name:
            self.db_name = f"workshop_{self.slug.replace('-', '_')}"
        super().save(*args, **kwargs)
    
    @property
    def is_trial(self):
        """Check if tenant is in trial period."""
        if self.trial_ends_at:
            return timezone.now() < self.trial_ends_at
        return False


class TenantBilling(models.Model):
    """
    Billing information for tenants.
    Integrated with Stripe.
    """
    BILLING_STATUS = [
        ('active', 'Active'),
        ('past_due', 'Past Due'),
        ('cancelled', 'Cancelled'),
        ('trialing', 'Trialing'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.OneToOneField(
        Tenant,
        on_delete=models.CASCADE,
        related_name='billing'
    )
    
    # Stripe Integration
    stripe_customer_id = models.CharField(max_length=100, blank=True)
    stripe_subscription_id = models.CharField(max_length=100, blank=True)
    
    # Billing Details
    billing_email = models.EmailField()
    billing_name = models.CharField(max_length=200, blank=True)
    billing_address = models.TextField(blank=True)
    
    # Payment Method
    payment_method_type = models.CharField(max_length=50, blank=True)
    payment_method_last4 = models.CharField(max_length=4, blank=True)
    
    # Status
    status = models.CharField(max_length=20, choices=BILLING_STATUS, default='trialing')
    billing_cycle = models.CharField(max_length=20, default='monthly')
    
    # Dates
    current_period_start = models.DateTimeField(null=True, blank=True)
    current_period_end = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'tenant_billing'
    
    def __str__(self):
        return f"Billing for {self.tenant.name}"


class FeatureFlag(models.Model):
    """
    Feature flags per subscription plan.
    Controls access to features based on tier.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Feature identification
    code = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    # Module grouping
    module = models.CharField(max_length=100)
    
    # Plan availability
    available_in_basic = models.BooleanField(default=False)
    available_in_premium = models.BooleanField(default=True)
    available_in_ultimate = models.BooleanField(default=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'feature_flags'
        ordering = ['module', 'name']
    
    def __str__(self):
        return f"{self.module}: {self.name}"
    
    def is_available_for_tier(self, tier):
        """Check if feature is available for a specific tier."""
        tier_mapping = {
            'basic': self.available_in_basic,
            'premium': self.available_in_premium,
            'ultimate': self.available_in_ultimate,
        }
        return tier_mapping.get(tier, False)


class SystemConfig(models.Model):
    """
    Global system configuration.
    Key-value pairs for system-wide settings.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    key = models.CharField(max_length=100, unique=True)
    value = models.TextField()
    value_type = models.CharField(max_length=20, default='string')  # string, int, bool, json
    description = models.TextField(blank=True)
    
    # Grouping
    category = models.CharField(max_length=100, default='general')
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'system_config'
        ordering = ['category', 'key']
    
    def __str__(self):
        return f"{self.category}.{self.key}"
    
    def get_value(self):
        """Get the typed value."""
        if self.value_type == 'int':
            return int(self.value)
        elif self.value_type == 'bool':
            return self.value.lower() in ('true', '1', 'yes')
        elif self.value_type == 'json':
            import json
            return json.loads(self.value)
        return self.value
