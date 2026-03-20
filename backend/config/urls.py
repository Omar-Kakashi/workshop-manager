"""
Workshop Manager - URL Configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # API v1
    path('api/v1/', include([
        # Authentication
        path('auth/', include('apps.authentication.urls')),
        
        # Tenants (Master DB operations)
        path('tenants/', include('apps.tenants.urls')),
        
        # Core modules
        path('users/', include('apps.users.urls')),
        path('customers/', include('apps.customers.urls')),
        path('vehicles/', include('apps.vehicles.urls')),
        path('operations/', include('apps.operations.urls')),
        path('inventory/', include('apps.inventory.urls')),
        path('finance/', include('apps.finance.urls')),
        path('hr/', include('apps.hr.urls')),
        path('notifications/', include('apps.notifications.urls')),
        path('reports/', include('apps.reports.urls')),
        path('integrations/', include('apps.integrations.urls')),
        
        # AI Module
        path('ai/', include('apps.ai.urls')),
    ])),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
