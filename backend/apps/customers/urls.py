"""
Customers URL Configuration - Phase 2
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CustomerViewSet, CustomerNoteViewSet, CustomerDocumentViewSet, CustomerRetentionTrackingViewSet

router = DefaultRouter()
router.register(r'customers', CustomerViewSet, basename='customer')
router.register(r'notes', CustomerNoteViewSet, basename='customer-note')
router.register(r'documents', CustomerDocumentViewSet, basename='customer-document')
router.register(r'retention-tracking', CustomerRetentionTrackingViewSet, basename='customer-retention-tracking')

app_name = 'customers'

urlpatterns = [
    path('', include(router.urls)),
]
