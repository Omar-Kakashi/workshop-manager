"""
Tenant Middleware

Identifies the current tenant from the request and sets it in thread-local storage.
"""
from django.http import JsonResponse
from django.db import connections
from django.conf import settings

from core.db_router import set_current_tenant, clear_current_tenant


class TenantMiddleware:
    """
    Middleware to identify and set the current tenant for each request.
    
    Tenant identification methods (in order of priority):
    1. X-Tenant-ID header
    2. JWT token claim
    3. Subdomain
    """
    
    # Paths that don't require tenant identification
    EXEMPT_PATHS = [
        '/api/v1/auth/',
        '/api/v1/tenants/register/',
        '/api/v1/tenants/plans/',
        '/admin/',
        '/api/schema/',
        '/api/docs/',
        '/api/redoc/',
        '/health/',
    ]
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Clear any existing tenant
        clear_current_tenant()
        
        # Check if path is exempt
        if self._is_exempt_path(request.path):
            return self.get_response(request)
        
        # Try to identify tenant
        tenant = self._get_tenant_from_request(request)
        
        if tenant:
            # Set tenant in thread-local storage
            set_current_tenant(tenant)
            
            # Ensure tenant database connection exists
            self._ensure_tenant_database(tenant)
            
            # Add tenant to request for easy access
            request.tenant = tenant
        
        response = self.get_response(request)
        
        # Clean up
        clear_current_tenant()
        
        return response
    
    def _is_exempt_path(self, path):
        """Check if the path is exempt from tenant identification."""
        return any(path.startswith(exempt) for exempt in self.EXEMPT_PATHS)
    
    def _get_tenant_from_request(self, request):
        """
        Extract tenant from the request.
        Returns a tenant object or None.
        """
        # Method 1: X-Tenant-ID header
        tenant_id = request.headers.get('X-Tenant-ID')
        if tenant_id:
            return self._get_tenant_by_id(tenant_id)
        
        # Method 2: From authenticated user
        if hasattr(request, 'user') and request.user.is_authenticated:
            if hasattr(request.user, 'tenant'):
                return request.user.tenant
        
        # Method 3: From JWT token (parsed by auth middleware)
        if hasattr(request, 'auth') and request.auth:
            tenant_id = request.auth.get('tenant_id')
            if tenant_id:
                return self._get_tenant_by_id(tenant_id)
        
        return None
    
    def _get_tenant_by_id(self, tenant_id):
        """Fetch tenant by ID from master database."""
        try:
            from apps.tenants.models import Tenant
            return Tenant.objects.get(id=tenant_id, is_active=True)
        except Exception:
            return None
    
    def _ensure_tenant_database(self, tenant):
        """
        Ensure the tenant's database connection is configured.
        Dynamically adds the tenant database to Django's DATABASES setting.
        """
        db_alias = tenant.db_name
        
        if db_alias not in connections.databases:
            # Create database configuration for tenant
            connections.databases[db_alias] = {
                'ENGINE': 'django.db.backends.postgresql',
                'NAME': db_alias,
                'USER': settings.DATABASES['default']['USER'],
                'PASSWORD': settings.DATABASES['default']['PASSWORD'],
                'HOST': settings.DATABASES['default']['HOST'],
                'PORT': settings.DATABASES['default']['PORT'],
            }
