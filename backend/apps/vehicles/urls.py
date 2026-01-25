"""
Vehicles URL Configuration - Phase 2
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    VehicleViewSet, VehiclePhotoViewSet, 
    DamageMarkerViewSet, VehicleDocumentViewSet
)

router = DefaultRouter()
router.register(r'vehicles', VehicleViewSet, basename='vehicle')
router.register(r'photos', VehiclePhotoViewSet, basename='vehicle-photo')
router.register(r'damage-markers', DamageMarkerViewSet, basename='damage-marker')
router.register(r'documents', VehicleDocumentViewSet, basename='vehicle-document')

app_name = 'vehicles'

urlpatterns = [
    path('', include(router.urls)),
]
