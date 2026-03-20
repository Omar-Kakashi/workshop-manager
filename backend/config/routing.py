"""
Workshop Manager - WebSocket Routing Configuration
"""
from django.urls import re_path
from apps.ai.consumers import AIAssistantConsumer, GanttDashboardConsumer

websocket_urlpatterns = [
    # Gantt Dashboard WebSocket - real-time job/bay/assignment updates
    re_path(r'ws/gantt/(?P<tenant_id>\w+)/$', GanttDashboardConsumer.as_asgi()),
    
    # AI Insights WebSocket - real-time insight notifications
    re_path(r'ws/ai-insights/(?P<tenant_id>\w+)/$', AIAssistantConsumer.as_asgi()),
]
