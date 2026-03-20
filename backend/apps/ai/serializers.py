"""AI Serializers."""
from rest_framework import serializers
from apps.ai.models import AIInsight, AIQueryLog, AIRecommendationAction


class AIRecommendationActionSerializer(serializers.ModelSerializer):
    """Serializer for AI recommendation actions."""
    
    action_type_display = serializers.CharField(source='get_action_type_display', read_only=True)
    action_status_display = serializers.CharField(source='get_action_status_display', read_only=True)
    executed_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = AIRecommendationAction
        fields = [
            'id',
            'insight',
            'action_type',
            'action_type_display',
            'action_status',
            'action_status_display',
            'action_data',
            'executed_by',
            'executed_by_name',
            'executed_at'
        ]
        read_only_fields = ['id', 'executed_at']
    
    def get_executed_by_name(self, obj):
        """Get full name of user who executed action."""
        if obj.executed_by:
            return obj.executed_by.get_full_name()
        return None


class AIInsightSerializer(serializers.ModelSerializer):
    """Serializer for AI insights."""
    
    insight_type_display = serializers.CharField(source='get_insight_type_display', read_only=True)
    severity_display = serializers.CharField(source='get_severity_display', read_only=True)
    dismissed_by_name = serializers.SerializerMethodField()
    actions = AIRecommendationActionSerializer(many=True, read_only=True)
    time_since_created = serializers.SerializerMethodField()
    
    class Meta:
        model = AIInsight
        fields = [
            'id',
            'tenant',
            'insight_type',
            'insight_type_display',
            'severity',
            'severity_display',
            'title',
            'description',
            'data',
            'recommendations',
            'created_at',
            'expires_at',
            'is_read',
            'is_dismissed',
            'dismissed_by',
            'dismissed_by_name',
            'dismissed_at',
            'actions',
            'time_since_created'
        ]
        read_only_fields = ['id', 'tenant', 'created_at', 'dismissed_at']
    
    def get_dismissed_by_name(self, obj):
        """Get full name of user who dismissed insight."""
        if obj.dismissed_by:
            return obj.dismissed_by.get_full_name()
        return None
    
    def get_time_since_created(self, obj):
        """Get human-readable time since creation."""
        from django.utils import timezone
        delta = timezone.now() - obj.created_at
        
        if delta.total_seconds() < 3600:
            minutes = int(delta.total_seconds() / 60)
            return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
        elif delta.total_seconds() < 86400:
            hours = int(delta.total_seconds() / 3600)
            return f"{hours} hour{'s' if hours != 1 else ''} ago"
        else:
            days = delta.days
            return f"{days} day{'s' if days != 1 else ''} ago"


class AIQueryLogSerializer(serializers.ModelSerializer):
    """Serializer for AI query logs."""
    
    user_name = serializers.SerializerMethodField()
    
    class Meta:
        model = AIQueryLog
        fields = [
            'id',
            'tenant',
            'user',
            'user_name',
            'query_text',
            'response_text',
            'response_data',
            'processing_time_ms',
            'created_at'
        ]
        read_only_fields = ['id', 'tenant', 'created_at']
    
    def get_user_name(self, obj):
        """Get full name of user who made query."""
        return obj.user.get_full_name()


class AIQueryRequestSerializer(serializers.Serializer):
    """Serializer for AI query requests."""
    
    query = serializers.CharField(
        required=True,
        max_length=1000,
        help_text='Question or request for the AI assistant'
    )
    context_filters = serializers.DictField(
        required=False,
        default=dict,
        help_text='Optional filters to narrow context (e.g., date range, specific technician)'
    )


class AIQueryResponseSerializer(serializers.Serializer):
    """Serializer for AI query responses."""
    
    query = serializers.CharField()
    response = serializers.CharField()
    data = serializers.DictField()
    processing_time_ms = serializers.IntegerField()
    created_at = serializers.DateTimeField()
