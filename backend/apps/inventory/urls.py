"""Inventory URL Configuration - Phase 3"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'categories', views.PartCategoryViewSet, basename='part-category')
router.register(r'suppliers', views.SupplierViewSet, basename='supplier')
router.register(r'warehouses', views.WarehouseViewSet, basename='warehouse')
router.register(r'parts', views.PartViewSet, basename='part')
router.register(r'stock', views.StockViewSet, basename='stock')
router.register(r'movements', views.StockMovementViewSet, basename='stock-movement')
router.register(r'purchase-orders', views.PurchaseOrderViewSet, basename='purchase-order')
router.register(r'alerts', views.StockAlertViewSet, basename='stock-alert')

app_name = 'inventory'

urlpatterns = [
    path('', include(router.urls)),
]
