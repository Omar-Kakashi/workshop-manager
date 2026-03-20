"""Gantt Dashboard API Views."""
from datetime import datetime, timedelta
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from apps.operations.gantt_utils import (
    calculate_bay_timeline,
    calculate_technician_timeline,
    calculate_available_capacity,
    calculate_promise_time,
    detect_scheduling_conflicts
)
from core.permissions import IsOwnerOrManager


class GanttDashboardViewSet(viewsets.ViewSet):
    """ViewSet for Gantt Dashboard data."""
    
    permission_classes = [IsAuthenticated, IsOwnerOrManager]
    
    @action(detail=False, methods=['get'])
    def bay_timeline(self, request):
        """Get bay timeline for Gantt chart."""
        tenant = request.user.tenant
        
        # Get date range from query params
        start_date = request.query_params.get('start_date', None)
        end_date = request.query_params.get('end_date', None)
        
        if not start_date:
            start_date = timezone.now()
        else:
            start_date = datetime.fromisoformat(start_date)
        
        if not end_date:
            end_date = start_date + timedelta(days=1)
        else:
            end_date = datetime.fromisoformat(end_date)
        
        timeline = calculate_bay_timeline(tenant, start_date, end_date)
        
        return Response({
            'start_date': start_date.isoformat(),
            'end_date': end_date.isoformat(),
            'timeline': timeline
        })
    
    @action(detail=False, methods=['get'])
    def technician_timeline(self, request):
        """Get technician timeline for Gantt chart."""
        tenant = request.user.tenant
        
        start_date = request.query_params.get('start_date', None)
        end_date = request.query_params.get('end_date', None)
        
        if not start_date:
            start_date = timezone.now()
        else:
            start_date = datetime.fromisoformat(start_date)
        
        if not end_date:
            end_date = start_date + timedelta(days=1)
        else:
            end_date = datetime.fromisoformat(end_date)
        
        timeline = calculate_technician_timeline(tenant, start_date, end_date)
        
        return Response({
            'start_date': start_date.isoformat(),
            'end_date': end_date.isoformat(),
            'timeline': timeline
        })
    
    @action(detail=False, methods=['get'])
    def capacity(self, request):
        """Get current workshop capacity."""
        tenant = request.user.tenant
        capacity = calculate_available_capacity(tenant)
        
        return Response(capacity)
    
    @action(detail=False, methods=['post'])
    def calculate_promise_time(self, request):
        """Calculate realistic promise time for a job."""
        tenant = request.user.tenant
        
        estimated_hours = float(request.data.get('estimated_hours', 2))
        priority = request.data.get('priority', 'normal')
        
        promise_time = calculate_promise_time(tenant, estimated_hours, priority)
        
        return Response({
            'estimated_hours': estimated_hours,
            'priority': priority,
            'recommended_promise_time': promise_time.isoformat(),
            'calculation_time': timezone.now().isoformat()
        })
    
    @action(detail=False, methods=['post'])
    def check_conflicts(self, request):
        """Check for scheduling conflicts."""
        tenant = request.user.tenant
        
        bay_id = request.data.get('bay_id')
        start_time = datetime.fromisoformat(request.data.get('start_time'))
        end_time = datetime.fromisoformat(request.data.get('end_time'))
        
        conflicts = detect_scheduling_conflicts(tenant, bay_id, start_time, end_time)
        
        return Response({
            'has_conflicts': len(conflicts) > 0,
            'conflict_count': len(conflicts),
            'conflicts': conflicts
        })
