"""AI App Admin."""
from django.contrib import admin
from apps.ai.models import AIInsight, AIQueryLog, AIRecommendationAction


@admin.register(AIInsight)
class AIInsightAdmin(admin.ModelAdmin):
    """Admin for AI insights."""
    
    list_display = [
        'title',
        'tenant',
        'insight_type',
        'severity',
        'created_at',
        'is_read',
        'is_dismissed'
    ]
    list_filter = ['insight_type', 'severity', 'is_read', 'is_dismissed', 'created_at']
    search_fields = ['title', 'description', 'tenant__name']
    readonly_fields = ['created_at', 'dismissed_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('tenant', 'insight_type', 'severity', 'title', 'description')
        }),
        ('Data', {
            'fields': ('data', 'recommendations')
        }),
        ('Status', {
            'fields': (
                'is_read',
                'is_dismissed',
                'dismissed_by',
                'dismissed_at',
                'created_at',
                'expires_at'
            )
        }),
    )


@admin.register(AIQueryLog)
class AIQueryLogAdmin(admin.ModelAdmin):
    """Admin for AI query logs."""
    
    list_display = ['user', 'tenant', 'query_text', 'processing_time_ms', 'created_at']
    list_filter = ['created_at', 'tenant']
    search_fields = ['query_text', 'response_text', 'user__email']
    readonly_fields = ['created_at']


@admin.register(AIRecommendationAction)
class AIRecommendationActionAdmin(admin.ModelAdmin):
    """Admin for AI recommendation actions."""
    
    list_display = ['insight', 'action_type', 'action_status', 'executed_by', 'executed_at']
    list_filter = ['action_type', 'action_status', 'executed_at']
    search_fields = ['insight__title']
    readonly_fields = ['executed_at']
