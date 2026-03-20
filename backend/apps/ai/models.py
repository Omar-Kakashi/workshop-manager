"""AI Workshop Assistant Models."""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

User = get_user_model()


class AIInsight(models.Model):
    """AI-generated insights and recommendations."""
    
    class InsightType(models.TextChoices):
        CAPACITY = 'capacity', _('Capacity Analysis')
        PRODUCTION = 'production', _('Production Objective')
        REVENUE = 'revenue', _('Revenue Opportunity')
        QUALITY = 'quality', _('Quality Control')
        RETENTION = 'retention', _('Customer Retention')
        PREDICTION = 'prediction', _('Predictive Analytics')
        COST = 'cost', _('Cost of Sale')
        PROMISE_TIME = 'promise_time', _('Promise Time Alert')
    
    class Severity(models.TextChoices):
        INFO = 'info', _('Information')
        WARNING = 'warning', _('Warning')
        CRITICAL = 'critical', _('Critical')
    
    tenant = models.ForeignKey(
        'tenants.Tenant',
        on_delete=models.CASCADE,
        related_name='ai_insights'
    )
    insight_type = models.CharField(
        max_length=20,
        choices=InsightType.choices
    )
    severity = models.CharField(
        max_length=10,
        choices=Severity.choices,
        default=Severity.INFO
    )
    title = models.CharField(max_length=255)
    description = models.TextField()
    data = models.JSONField(
        default=dict,
        help_text='Supporting metrics and data'
    )
    recommendations = models.JSONField(
        default=list,
        help_text='Array of recommended actions'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text='When this insight becomes irrelevant'
    )
    is_read = models.BooleanField(default=False)
    is_dismissed = models.BooleanField(default=False)
    dismissed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='dismissed_insights'
    )
    dismissed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'ai_insight'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['tenant', 'insight_type']),
            models.Index(fields=['tenant', 'severity']),
            models.Index(fields=['tenant', 'is_read']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.get_insight_type_display()}: {self.title}"


class AIQueryLog(models.Model):
    """Log of AI assistant queries and responses."""
    
    tenant = models.ForeignKey(
        'tenants.Tenant',
        on_delete=models.CASCADE,
        related_name='ai_queries'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='ai_queries'
    )
    query_text = models.TextField(
        help_text='User question or request'
    )
    response_text = models.TextField(
        help_text='AI assistant response'
    )
    response_data = models.JSONField(
        default=dict,
        help_text='Structured data backing the response'
    )
    processing_time_ms = models.IntegerField(
        help_text='Time taken to generate response in milliseconds'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'ai_query_log'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['tenant', 'user']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.get_full_name()}: {self.query_text[:50]}..."


class AIRecommendationAction(models.Model):
    """Track actions taken on AI recommendations."""
    
    class ActionType(models.TextChoices):
        CALL_CUSTOMER = 'call_customer', _('Call Customer')
        SCHEDULE_MEETING = 'schedule_meeting', _('Schedule Meeting')
        SEND_CAMPAIGN = 'send_campaign', _('Send Campaign')
        ASSIGN_JOB = 'assign_job', _('Assign Job')
        ADJUST_SCHEDULE = 'adjust_schedule', _('Adjust Schedule')
        ORDER_PARTS = 'order_parts', _('Order Parts')
        TRAINING = 'training', _('Schedule Training')
    
    class ActionStatus(models.TextChoices):
        PENDING = 'pending', _('Pending')
        COMPLETED = 'completed', _('Completed')
        DISMISSED = 'dismissed', _('Dismissed')
    
    insight = models.ForeignKey(
        AIInsight,
        on_delete=models.CASCADE,
        related_name='actions'
    )
    action_type = models.CharField(
        max_length=20,
        choices=ActionType.choices
    )
    action_status = models.CharField(
        max_length=10,
        choices=ActionStatus.choices,
        default=ActionStatus.PENDING
    )
    action_data = models.JSONField(
        default=dict,
        help_text='Data specific to this action type'
    )
    executed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='executed_actions'
    )
    executed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'ai_recommendation_action'
        ordering = ['-executed_at']
        indexes = [
            models.Index(fields=['insight']),
            models.Index(fields=['action_status']),
        ]
    
    def __str__(self):
        return f"{self.get_action_type_display()} - {self.get_action_status_display()}"