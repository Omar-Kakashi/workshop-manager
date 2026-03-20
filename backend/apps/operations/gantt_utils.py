"""Gantt Dashboard Utility Functions."""
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from django.db.models import Q, Sum
from django.utils import timezone

from apps.operations.models import JobCard, JobAssignment, Bay
from apps.users.models import User


def calculate_bay_timeline(tenant, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
    """
    Calculate bay timeline data for Gantt chart.
    
    Args:
        tenant: Tenant instance
        start_date: Start of timeline
        end_date: End of timeline
    
    Returns:
        List of bay timeline items
    """
    bays = Bay.objects.filter(is_active=True)
    timeline = []
    
    for bay in bays:
        # Get jobs in this bay during the time range
        jobs = JobCard.objects.filter(
            assigned_bay=bay,
            status__in=['pending', 'in_progress', 'waiting_parts', 'on_hold', 'work_completed', 'quality_check', 'ready']
        ).select_related('customer', 'vehicle')
        
        bay_data = {
            'bay_id': bay.id,
            'bay_name': bay.name,
            'bay_type': bay.bay_type,
            'jobs': []
        }
        
        for job in jobs:
            job_data = {
                'job_id': job.id,
                'job_number': job.job_number,
                'customer_name': job.customer.name,
                'vehicle': f"{job.vehicle.make} {job.vehicle.model}",
                'status': job.status,
                'started_at': job.work_started_at.isoformat() if job.work_started_at else None,
                'promised_at': job.promised_date.isoformat() if job.promised_date else None,
                'estimated_hours': float(job.estimated_hours) if job.estimated_hours else 0,
                'priority': job.priority if hasattr(job, 'priority') else 'normal'
            }
            bay_data['jobs'].append(job_data)
        
        timeline.append(bay_data)
    
    return timeline


def calculate_technician_timeline(tenant, start_date: datetime, end_date: datetime) -> List[Dict[str, Any]]:
    """
    Calculate technician timeline data for Gantt chart.
    
    Args:
        tenant: Tenant instance
        start_date: Start of timeline
        end_date: End of timeline
    
    Returns:
        List of technician timeline items
    """
    technicians = User.objects.filter(
        role__name__in=['Technician', 'Senior Technician'],
        is_active=True
    )
    
    timeline = []
    today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
    
    for tech in technicians:
        # Get assignments for this technician
        assignments = JobAssignment.objects.filter(
            job__isnull=False,
            technician=tech,
            status__in=['assigned', 'in_progress', 'paused']
        ).select_related('job', 'job__customer', 'job__vehicle')
        
        # Calculate today's progress
        completed_today = JobAssignment.objects.filter(
            job__isnull=False,
            technician=tech,
            status='completed',
            completed_at__gte=today_start
        ).aggregate(
            total_hours=Sum('actual_hours')
        )['total_hours'] or 0
        
        tech_profile = getattr(tech, 'technician_profile', None)
        daily_objective = getattr(tech_profile, 'daily_objective_hours', 5.5) if tech_profile else 5.5
        
        tech_data = {
            'technician_id': tech.id,
            'technician_name': tech.get_full_name(),
            'specialty': tech_profile.specialty if tech_profile and hasattr(tech_profile, 'specialty') else 'General',
            'daily_objective': float(daily_objective),
            'completed_hours': float(completed_today),
            'progress_percentage': round((completed_today / daily_objective * 100), 1) if daily_objective > 0 else 0,
            'assignments': []
        }
        
        for assignment in assignments:
            assignment_data = {
                'assignment_id': assignment.id,
                'job_id': assignment.job.id,
                'job_number': assignment.job.job_number,
                'customer_name': assignment.job.customer.name,
                'vehicle': f"{assignment.job.vehicle.make} {assignment.job.vehicle.model}",
                'status': assignment.status,
                'estimated_hours': float(assignment.estimated_hours) if assignment.estimated_hours else 0,
                'actual_hours': float(assignment.actual_hours) if assignment.actual_hours else 0,
                'started_at': assignment.started_at.isoformat() if assignment.started_at else None
            }
            tech_data['assignments'].append(assignment_data)
        
        timeline.append(tech_data)
    
    return timeline


def calculate_available_capacity(tenant) -> Dict[str, Any]:
    """
    Calculate available workshop capacity.
    
    Args:
        tenant: Tenant instance
    
    Returns:
        Dictionary with capacity information
    """
    # Bay capacity
    total_bays = Bay.objects.filter(is_active=True).count()
    occupied_bays = JobCard.objects.filter(
        status__in=['in_progress', 'waiting_parts', 'on_hold'],
        assigned_bay__isnull=False
    ).count()
    free_bays = total_bays - occupied_bays
    
    # Technician capacity
    total_techs = User.objects.filter(
        role__name__in=['Technician', 'Senior Technician'],
        is_active=True
    ).count()
    
    busy_techs = JobAssignment.objects.filter(
        status__in=['in_progress', 'paused']
    ).values('technician').distinct().count()
    
    available_techs = total_techs - busy_techs
    
    # Time remaining today
    now = timezone.now()
    end_of_day = now.replace(hour=18, minute=0, second=0, microsecond=0)  # 6 PM
    
    if now < end_of_day:
        hours_remaining = (end_of_day - now).total_seconds() / 3600
    else:
        hours_remaining = 0
    
    # Estimate remaining capacity
    estimated_capacity_hours = min(free_bays, available_techs) * hours_remaining
    estimated_revenue_potential = estimated_capacity_hours * 250  # AED per hour
    
    return {
        'bays': {
            'total': total_bays,
            'occupied': occupied_bays,
            'free': free_bays,
            'utilization_percentage': round((occupied_bays / total_bays * 100), 1) if total_bays > 0 else 0
        },
        'technicians': {
            'total': total_techs,
            'busy': busy_techs,
            'available': available_techs,
            'utilization_percentage': round((busy_techs / total_techs * 100), 1) if total_techs > 0 else 0
        },
        'time': {
            'current_time': now.isoformat(),
            'end_of_day': end_of_day.isoformat(),
            'hours_remaining': round(hours_remaining, 1)
        },
        'capacity': {
            'estimated_hours': round(estimated_capacity_hours, 1),
            'estimated_revenue_potential': round(estimated_revenue_potential, 2)
        }
    }


def calculate_promise_time(tenant, estimated_hours: float, priority: str = 'normal') -> datetime:
    """
    Calculate realistic promise time based on current capacity.
    
    Args:
        tenant: Tenant instance
        estimated_hours: Estimated job hours
        priority: Job priority (urgent, high, normal, low)
    
    Returns:
        Recommended promise time
    """
    now = timezone.now()
    capacity = calculate_available_capacity(tenant)
    
    # Get queue of pending jobs
    pending_hours = JobCard.objects.filter(
        status='pending'
    ).aggregate(
        total=Sum('estimated_hours')
    )['total'] or 0
    
    # Calculate wait time based on capacity
    if capacity['technicians']['available'] > 0:
        wait_hours = pending_hours / capacity['technicians']['available']
    else:
        wait_hours = pending_hours  # If no techs available, assume serial processing
    
    # Add buffer based on priority
    buffer_multiplier = {
        'urgent': 1.1,
        'high': 1.2,
        'medium': 1.3,
        'normal': 1.3,
        'low': 1.5
    }
    
    total_hours = wait_hours + (estimated_hours * buffer_multiplier.get(priority, 1.3))
    
    # Calculate promise time
    promise_time = now + timedelta(hours=total_hours)
    
    # Round to next hour
    promise_time = promise_time.replace(minute=0, second=0, microsecond=0)
    if promise_time.minute > 0:
        promise_time += timedelta(hours=1)
    
    # Don't promise outside business hours (adjust to next business day)
    if promise_time.hour >= 18:  # After 6 PM
        next_day = promise_time + timedelta(days=1)
        promise_time = next_day.replace(hour=9, minute=0, second=0, microsecond=0)
    elif promise_time.hour < 9:  # Before 9 AM
        promise_time = promise_time.replace(hour=9, minute=0, second=0, microsecond=0)
    
    return promise_time


def detect_scheduling_conflicts(tenant, bay_id: int, start_time: datetime, end_time: datetime) -> List[Dict[str, Any]]:
    """
    Detect scheduling conflicts for a bay.
    
    Args:
        tenant: Tenant instance
        bay_id: Bay ID
        start_time: Proposed start time
        end_time: Proposed end time
    
    Returns:
        List of conflicting jobs
    """
    conflicts = JobCard.objects.filter(
        assigned_bay_id=bay_id,
        status__in=['pending', 'in_progress', 'waiting_parts', 'on_hold']
    ).filter(
        Q(work_started_at__lte=end_time, promised_date__gte=start_time) |
        Q(work_started_at__isnull=True, promised_date__gte=start_time, promised_date__lte=end_time)
    ).select_related('customer', 'vehicle')
    
    conflict_list = []
    for job in conflicts:
        conflict_list.append({
            'job_id': job.id,
            'job_number': job.job_number,
            'customer': job.customer.name,
            'vehicle': f"{job.vehicle.make} {job.vehicle.model}",
            'start_time': job.work_started_at.isoformat() if job.work_started_at else None,
            'end_time': job.promised_date.isoformat() if job.promised_date else None
        })
    
    return conflict_list
