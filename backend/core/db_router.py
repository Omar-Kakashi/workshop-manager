"""
Multi-Tenant Database Router

Routes database operations to the appropriate database based on:
1. Master database for tenant management tables
2. Tenant-specific database for all other operations
"""
import threading

# Thread-local storage for current tenant
_thread_locals = threading.local()


def get_current_tenant():
    """Get the current tenant from thread-local storage."""
    return getattr(_thread_locals, 'tenant', None)


def set_current_tenant(tenant):
    """Set the current tenant in thread-local storage."""
    _thread_locals.tenant = tenant


def clear_current_tenant():
    """Clear the current tenant from thread-local storage."""
    if hasattr(_thread_locals, 'tenant'):
        del _thread_locals.tenant


class TenantDatabaseRouter:
    """
    Database router for multi-tenant architecture.
    
    Routes queries to the appropriate database:
    - Master database ('default'): Tenant, SubscriptionPlan, TenantBilling, etc.
    - Tenant database: All other models
    """
    
    # Models that should always use the master database
    MASTER_DB_MODELS = {
        'tenants.tenant',
        'tenants.subscriptionplan',
        'tenants.tenantbilling',
        'tenants.featureflag',
        'tenants.systemconfig',
        # Django internal models
        'auth.permission',
        'contenttypes.contenttype',
        'sessions.session',
        'admin.logentry',
        'sites.site',
        'socialaccount.socialapp',
        'socialaccount.socialtoken',
        'socialaccount.socialaccount',
        'account.emailaddress',
        'account.emailconfirmation',
        'django_celery_beat.periodictask',
        'django_celery_beat.intervalschedule',
        'django_celery_beat.crontabschedule',
        'django_celery_beat.solarschedule',
        'django_celery_beat.clockedschedule',
        'django_celery_results.taskresult',
        'django_celery_results.chordcounter',
        'django_celery_results.groupresult',
        'token_blacklist.blacklistedtoken',
        'token_blacklist.outstandingtoken',
    }
    
    # Apps that should always use the master database
    MASTER_DB_APPS = {
        'auth',
        'contenttypes',
        'sessions',
        'admin',
        'sites',
        'socialaccount',
        'account',
        'django_celery_beat',
        'django_celery_results',
        'token_blacklist',
    }
    
    def _get_model_identifier(self, model):
        """Get model identifier as 'app_label.model_name'."""
        return f'{model._meta.app_label}.{model._meta.model_name}'
    
    def _is_master_model(self, model):
        """Check if model should use master database."""
        model_id = self._get_model_identifier(model)
        return (
            model_id in self.MASTER_DB_MODELS or
            model._meta.app_label in self.MASTER_DB_APPS
        )
    
    def _get_tenant_db(self):
        """Get the current tenant's database alias."""
        tenant = get_current_tenant()
        if tenant and hasattr(tenant, 'db_name'):
            return tenant.db_name
        return 'default'
    
    def db_for_read(self, model, **hints):
        """
        Route read operations to the appropriate database.
        """
        if self._is_master_model(model):
            return 'default'
        return self._get_tenant_db()
    
    def db_for_write(self, model, **hints):
        """
        Route write operations to the appropriate database.
        """
        if self._is_master_model(model):
            return 'default'
        return self._get_tenant_db()
    
    def allow_relation(self, obj1, obj2, **hints):
        """
        Allow relations only within the same database.
        """
        db1 = self.db_for_read(obj1.__class__)
        db2 = self.db_for_read(obj2.__class__)
        
        if db1 and db2:
            return db1 == db2
        return None
    
    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """
        Control which models can be migrated to which database.
        """
        # Master database models
        if app_label in self.MASTER_DB_APPS:
            return db == 'default'
        
        if model_name:
            model_id = f'{app_label}.{model_name}'
            if model_id in self.MASTER_DB_MODELS:
                return db == 'default'
        
        # Tenant apps can migrate to any database
        if app_label == 'tenants':
            return db == 'default'
        
        # For tenant databases, allow migrations
        if db != 'default':
            return True
        
        return None
