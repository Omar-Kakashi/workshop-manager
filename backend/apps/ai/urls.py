"""AI URL Configuration."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.ai import views

app_name = 'ai'

router = DefaultRouter()
router.register(r'insights', views.AIInsightViewSet, basename='insight')
router.register(r'queries', views.AIQueryViewSet, basename='query')
router.register(r'actions', views.AIRecommendationActionViewSet, basename='action')

urlpatterns = [
    path('', include(router.urls)),
]
