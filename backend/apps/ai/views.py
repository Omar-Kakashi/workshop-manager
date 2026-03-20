"""AI Views and API Endpoints."""
from datetime import datetime, timedelta
from django.utils import timezone
from django.db.models import Q
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.ai.models import AIInsight, AIQueryLog, AIRecommendationAction
from apps.ai.serializers import (
    AIInsightSerializer,
    AIQueryLogSerializer,
    AIRecommendationActionSerializer,
    AIQueryRequestSerializer,
    AIQueryResponseSerializer
)
from apps.ai.services import ai_service
from apps.ai.generators import (
    CapacityInsightGenerator,
    ProductionObjectiveInsightGenerator,
    PromiseTimeInsightGenerator,
    RevenueInsightGenerator,
    RetentionInsightGenerator
)
from core.permissions import IsOwnerOrManager


class AIInsightViewSet(viewsets.ModelViewSet):
    """ViewSet for AI insights."""
    
    serializer_class = AIInsightSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrManager]
    
    def get_queryset(self):
        """Get insights for current tenant."""
        user = self.request.user
        queryset = AIInsight.objects.filter(tenant=user.tenant)
        
        # Filter by type
        insight_type = self.request.query_params.get('type', None)
        if insight_type:
            queryset = queryset.filter(insight_type=insight_type)
        
        # Filter by severity
        severity = self.request.query_params.get('severity', None)
        if severity:
            queryset = queryset.filter(severity=severity)
        
        # Filter by read status
        is_read = self.request.query_params.get('is_read', None)
        if is_read is not None:
            queryset = queryset.filter(is_read=is_read.lower() == 'true')
        
        # Filter by dismissed status
        is_dismissed = self.request.query_params.get('is_dismissed', None)
        if is_dismissed is not None:
            queryset = queryset.filter(is_dismissed=is_dismissed.lower() == 'true')
        
        # Exclude expired insights
        exclude_expired = self.request.query_params.get('exclude_expired', 'true')
        if exclude_expired.lower() == 'true':
            queryset = queryset.filter(
                Q(expires_at__isnull=True) | Q(expires_at__gt=timezone.now())
            )
        
        return queryset.select_related('dismissed_by').prefetch_related('actions')
    
    def perform_create(self, serializer):
        """Set tenant when creating insight."""
        serializer.save(tenant=self.request.user.tenant)
    
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Mark insight as read."""
        insight = self.get_object()
        insight.is_read = True
        insight.save()
        
        serializer = self.get_serializer(insight)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def dismiss(self, request, pk=None):
        """Dismiss an insight."""
        insight = self.get_object()
        insight.is_dismissed = True
        insight.dismissed_by = request.user
        insight.dismissed_at = timezone.now()
        insight.save()
        
        serializer = self.get_serializer(insight)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def generate_all(self, request):
        """Generate all insights for current tenant."""
        tenant = request.user.tenant
        
        generators = [
            CapacityInsightGenerator(tenant),
            ProductionObjectiveInsightGenerator(tenant),
            PromiseTimeInsightGenerator(tenant),
            RevenueInsightGenerator(tenant),
            RetentionInsightGenerator(tenant)
        ]
        
        all_insights = []
        for generator in generators:
            insights = generator.generate()
            
            # Save insights to database
            for insight in insights:
                insight.save()
                all_insights.append(insight)
        
        serializer = self.get_serializer(all_insights, many=True)
        return Response({
            'count': len(all_insights),
            'insights': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get summary of insights by type and severity."""
        tenant = request.user.tenant
        
        # Get active insights (not expired, not dismissed)
        active_insights = AIInsight.objects.filter(
            tenant=tenant,
            is_dismissed=False
        ).filter(
            Q(expires_at__isnull=True) | Q(expires_at__gt=timezone.now())
        )
        
        summary = {
            'total': active_insights.count(),
            'unread': active_insights.filter(is_read=False).count(),
            'by_severity': {
                'critical': active_insights.filter(severity='critical').count(),
                'warning': active_insights.filter(severity='warning').count(),
                'info': active_insights.filter(severity='info').count()
            },
            'by_type': {}
        }
        
        # Count by type
        for insight_type, _ in AIInsight.InsightType.choices:
            count = active_insights.filter(insight_type=insight_type).count()
            if count > 0:
                summary['by_type'][insight_type] = count
        
        return Response(summary)


class AIQueryViewSet(viewsets.ModelViewSet):
    """ViewSet for AI queries."""
    
    serializer_class = AIQueryLogSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrManager]
    
    def get_queryset(self):
        """Get query logs for current user."""
        user = self.request.user
        return AIQueryLog.objects.filter(
            tenant=user.tenant,
            user=user
        )
    
    @action(detail=False, methods=['post'])
    def ask(self, request):
        """Ask the AI assistant a question."""
        serializer = AIQueryRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        query_text = serializer.validated_data['query']
        context_filters = serializer.validated_data.get('context_filters', {})
        
        # Build context from workshop data
        context = self._build_context(request.user.tenant, context_filters)
        
        # Query AI service
        result = ai_service.query(
            prompt=query_text,
            context=context
        )
        
        # Save query log
        query_log = AIQueryLog.objects.create(
            tenant=request.user.tenant,
            user=request.user,
            query_text=query_text,
            response_text=result['response_text'],
            response_data=result['response_data'],
            processing_time_ms=result['processing_time_ms']
        )
        
        response_serializer = AIQueryResponseSerializer({
            'query': query_text,
            'response': result['response_text'],
            'data': result['response_data'],
            'processing_time_ms': result['processing_time_ms'],
            'created_at': query_log.created_at
        })
        
        return Response(response_serializer.data)
    
    def _build_context(self, tenant, filters):
        """Build context dictionary from workshop data."""
        from apps.operations.models import JobCard, JobAssignment, Bay
        from apps.users.models import User
        from django.db.models import Count, Sum, Avg
        
        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Workshop info
        workshop_profile = getattr(tenant, 'workshop_profile', None)
        workshop_info = {
            'name': tenant.name,
            'tier': workshop_profile.tier if workshop_profile else 'unknown',
            'current_time': now.strftime('%Y-%m-%d %I:%M %p')
        }
        
        # Current jobs
        current_jobs = JobCard.objects.filter(
            tenant=tenant,
            status__in=['pending', 'in_progress', 'paused', 'awaiting_parts']
        ).values(
            'job_number', 'status', 'customer__name', 'vehicle__make',
            'vehicle__model', 'promised_at'
        )[:10]  # Limit to 10 for context size
        
        current_jobs_list = [
            f"{job['job_number']} - {job['customer__name']} - "
            f"{job['vehicle__make']} {job['vehicle__model']} - "
            f"{job['status']} - Due: {job['promised_at'].strftime('%I:%M %p') if job['promised_at'] else 'N/A'}"
            for job in current_jobs
        ]
        
        # Technicians
        technicians = User.objects.filter(
            tenant=tenant,
            role__name__in=['Technician', 'Senior Technician'],
            is_active=True
        )
        
        tech_list = []
        for tech in technicians:
            # Get today's progress
            completed_today = JobAssignment.objects.filter(
                job_card__tenant=tenant,
                technician=tech,
                status='completed',
                completed_at__gte=today_start
            ).aggregate(total_hours=Sum('actual_hours'))['total_hours'] or 0
            
            active_jobs = JobAssignment.objects.filter(
                job_card__tenant=tenant,
                technician=tech,
                status__in=['pending', 'in_progress']
            ).count()
            
            tech_profile = getattr(tech, 'technician_profile', None)
            daily_objective = getattr(tech_profile, 'daily_objective_hours', 5.5) if tech_profile else 5.5
            
            tech_list.append(
                f"{tech.get_full_name()} - {completed_today:.1f}/{daily_objective}h today - "
                f"{active_jobs} active job{'s' if active_jobs != 1 else ''}"
            )
        
        # Performance metrics
        today_completed = JobCard.objects.filter(
            tenant=tenant,
            status__in=['completed', 'invoiced'],
            completed_at__gte=today_start
        )
        
        today_revenue = today_completed.aggregate(
            total=Sum('final_amount')
        )['total'] or 0
        
        today_jobs_count = today_completed.count()
        
        daily_target = getattr(workshop_profile, 'daily_revenue_target', 15000) if workshop_profile else 15000
        
        performance_metrics = {
            'today_revenue': f"{today_revenue:.2f} AED",
            'today_jobs_completed': today_jobs_count,
            'daily_revenue_target': f"{daily_target:.2f} AED",
            'progress_to_target': f"{(today_revenue/daily_target*100):.1f}%" if daily_target > 0 else 'N/A'
        }
        
        # Capacity info
        total_bays = Bay.objects.filter(tenant=tenant, is_active=True).count()
        occupied_bays = JobCard.objects.filter(
            tenant=tenant,
            status__in=['in_progress', 'paused'],
            bay__isnull=False
        ).count()
        
        capacity_info = {
            'total_bays': total_bays,
            'occupied_bays': occupied_bays,
            'free_bays': total_bays - occupied_bays,
            'utilization': f"{(occupied_bays/total_bays*100):.1f}%" if total_bays > 0 else 'N/A'
        }
        
        return {
            'workshop_info': workshop_info,
            'current_jobs': current_jobs_list,
            'technicians': tech_list,
            'performance_metrics': performance_metrics,
            'capacity_info': capacity_info
        }
    
    @action(detail=False, methods=['get'])
    def history(self, request):
        """Get query history for current user."""
        limit = int(request.query_params.get('limit', 20))
        
        queries = self.get_queryset()[:limit]
        serializer = self.get_serializer(queries, many=True)
        
        return Response(serializer.data)


class AIRecommendationActionViewSet(viewsets.ModelViewSet):
    """ViewSet for AI recommendation actions."""
    
    serializer_class = AIRecommendationActionSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrManager]
    
    def get_queryset(self):
        """Get actions for current tenant."""
        user = self.request.user
        return AIRecommendationAction.objects.filter(
            insight__tenant=user.tenant
        ).select_related('insight', 'executed_by')
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Mark action as completed."""
        action_obj = self.get_object()
        action_obj.action_status = AIRecommendationAction.ActionStatus.COMPLETED
        action_obj.executed_by = request.user
        action_obj.executed_at = timezone.now()
        action_obj.save()
        
        serializer = self.get_serializer(action_obj)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def dismiss(self, request, pk=None):
        """Dismiss action."""
        action_obj = self.get_object()
        action_obj.action_status = AIRecommendationAction.ActionStatus.DISMISSED
        action_obj.executed_by = request.user
        action_obj.executed_at = timezone.now()
        action_obj.save()
        
        serializer = self.get_serializer(action_obj)
        return Response(serializer.data)
