"""
Tenant Services

Business logic for tenant management.
"""
from django.db import connection
from django.conf import settings
from django.utils import timezone
from django.utils.text import slugify
from datetime import timedelta
import logging

from .models import Tenant, SubscriptionPlan, TenantBilling

logger = logging.getLogger(__name__)


class TenantService:
    """
    Service for tenant operations.
    Handles registration, database creation, and management.
    """
    
    TRIAL_DAYS = 14
    
    def register_tenant(self, validated_data):
        """
        Register a new tenant.
        
        Steps:
        1. Create tenant record in master database
        2. Create tenant database
        3. Run migrations on tenant database
        4. Create owner user in tenant database
        5. Generate JWT tokens
        
        Returns dict with tenant, access_token, refresh_token
        """
        from apps.users.models import User
        from rest_framework_simplejwt.tokens import RefreshToken
        
        # Extract owner data
        owner_email = validated_data['owner_email']
        owner_password = validated_data['owner_password']
        owner_first_name = validated_data['owner_first_name']
        owner_last_name = validated_data['owner_last_name']
        
        # Get subscription plan (default to basic if not provided)
        plan_id = validated_data.get('subscription_plan_id')
        if plan_id:
            plan = SubscriptionPlan.objects.get(id=plan_id)
        else:
            plan = SubscriptionPlan.objects.filter(tier='basic', is_active=True).first()
        
        # Generate slug from name
        base_slug = slugify(validated_data['name'])
        slug = self._generate_unique_slug(base_slug)
        
        # Create tenant
        tenant = Tenant.objects.create(
            name=validated_data['name'],
            slug=slug,
            business_name=validated_data.get('business_name', ''),
            email=owner_email,
            owner_email=owner_email,
            phone=validated_data.get('phone', ''),
            country=validated_data.get('country', 'AE'),
            timezone=validated_data.get('timezone', 'Asia/Dubai'),
            currency=validated_data.get('currency', 'AED'),
            language=validated_data.get('language', 'en'),
            subscription_plan=plan,
            status='pending',
            trial_ends_at=timezone.now() + timedelta(days=self.TRIAL_DAYS),
        )
        
        # Create tenant database
        self._create_tenant_database(tenant)
        
        # Run migrations on tenant database
        self._run_tenant_migrations(tenant)
        
        # Create owner user in tenant database
        user = self._create_owner_user(
            tenant=tenant,
            email=owner_email,
            password=owner_password,
            first_name=owner_first_name,
            last_name=owner_last_name,
        )
        
        # Create billing record
        TenantBilling.objects.create(
            tenant=tenant,
            billing_email=owner_email,
            status='trialing',
        )
        
        # Update tenant status
        tenant.status = 'active'
        tenant.save()
        
        # Generate tokens
        refresh = RefreshToken.for_user(user)
        refresh['tenant_id'] = str(tenant.id)
        
        logger.info(f"Tenant registered successfully: {tenant.name} ({tenant.slug})")
        
        return {
            'tenant': tenant,
            'user': user,
            'access_token': str(refresh.access_token),
            'refresh_token': str(refresh),
        }
    
    def _generate_unique_slug(self, base_slug):
        """Generate a unique slug for the tenant."""
        slug = base_slug
        counter = 1
        while Tenant.objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
        return slug
    
    def _create_tenant_database(self, tenant):
        """
        Create a new database for the tenant.
        """
        db_name = tenant.db_name
        
        with connection.cursor() as cursor:
            # Check if database already exists
            cursor.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s",
                [db_name]
            )
            if not cursor.fetchone():
                # Create database
                # Note: CREATE DATABASE cannot run inside a transaction
                cursor.execute(f'COMMIT')
                cursor.execute(f'CREATE DATABASE "{db_name}"')
                logger.info(f"Created database: {db_name}")
    
    def _run_tenant_migrations(self, tenant):
        """
        Run Django migrations on the tenant database.
        """
        from django.core.management import call_command
        from django.db import connections
        
        db_name = tenant.db_name
        
        # Add database configuration
        connections.databases[db_name] = {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': db_name,
            'USER': settings.DATABASES['default']['USER'],
            'PASSWORD': settings.DATABASES['default']['PASSWORD'],
            'HOST': settings.DATABASES['default']['HOST'],
            'PORT': settings.DATABASES['default']['PORT'],
        }
        
        # Run migrations
        call_command('migrate', database=db_name, verbosity=0)
        logger.info(f"Migrations complete for database: {db_name}")
    
    def _create_owner_user(self, tenant, email, password, first_name, last_name):
        """
        Create the owner user in the tenant database.
        """
        from apps.users.models import User
        from core.db_router import set_current_tenant, clear_current_tenant
        
        # Set current tenant for database routing
        set_current_tenant(tenant)
        
        try:
            # Create user
            user = User.objects.create_user(
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                role='owner',
                is_active=True,
            )
            logger.info(f"Created owner user: {email}")
            return user
        finally:
            clear_current_tenant()
    
    def suspend_tenant(self, tenant):
        """Suspend a tenant (e.g., for non-payment)."""
        tenant.status = 'suspended'
        tenant.is_active = False
        tenant.save()
        logger.info(f"Tenant suspended: {tenant.name}")
    
    def reactivate_tenant(self, tenant):
        """Reactivate a suspended tenant."""
        tenant.status = 'active'
        tenant.is_active = True
        tenant.save()
        logger.info(f"Tenant reactivated: {tenant.name}")
    
    def delete_tenant(self, tenant, hard_delete=False):
        """
        Delete a tenant.
        
        Soft delete: Mark as cancelled
        Hard delete: Remove database and record
        """
        if hard_delete:
            # Drop database
            db_name = tenant.db_name
            with connection.cursor() as cursor:
                cursor.execute(f'COMMIT')
                cursor.execute(f'DROP DATABASE IF EXISTS "{db_name}"')
            
            # Delete record
            tenant.delete()
            logger.info(f"Tenant hard deleted: {tenant.name}")
        else:
            tenant.status = 'cancelled'
            tenant.is_active = False
            tenant.save()
            logger.info(f"Tenant soft deleted: {tenant.name}")
