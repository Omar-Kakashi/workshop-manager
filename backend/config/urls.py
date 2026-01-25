"""
Workshop Manager - URL Configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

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
    ])),
    
    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]

# Serve static and media files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Custom admin site configuration
admin.site.site_header = 'Workshop Manager Admin'
admin.site.site_title = 'Workshop Manager'
admin.site.index_title = 'Administration'
