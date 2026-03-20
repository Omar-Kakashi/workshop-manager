"""AI Insight Generators - Automated analysis of workshop data."""
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from django.db.models import Count, Avg, Sum, F, Q
from django.utils import timezone
from apps.ai.models import AIInsight
from apps.operations.models import JobCard, JobAssignment
from apps.users.models import User
from apps.customers.models import Customer


class InsightGenerator:
    """Base class for generating insights."""
    
    def __init__(self, tenant):
        self.tenant = tenant
    
    def generate(self) -> List[AIInsight]:
        """Generate insights for this tenant. Override in subclasses."""
        raise NotImplementedError


class CapacityInsightGenerator(InsightGenerator):
    """Generate insights about bay and technician capacity."""
    
    def generate(self) -> List[AIInsight]:
        """Analyze current capacity utilization."""
        insights = []
        now = timezone.now()
        
        # Find idle bays
        from apps.operations.models import Bay
        bays = Bay.objects.filter(tenant=self.tenant, is_active=True)
        
        for bay in bays:
            # Check if bay has been idle for 3+ hours
            latest_job = JobCard.objects.filter(
                tenant=self.tenant,
                bay=bay,
                status__in=['in_progress', 'paused']
            ).order_by('-updated_at').first()
            
            if not latest_job:
                # Bay is idle - check how long
                last_completed = JobCard.objects.filter(
                    tenant=self.tenant,
                    bay=bay,
                    status='completed'
                ).order_by('-completed_at').first()
                
                if last_completed:
                    idle_hours = (now - last_completed.completed_at).total_seconds() / 3600
                    
                    if idle_hours >= 3:
                        insights.append(AIInsight(
                            tenant=self.tenant,
                            insight_type=AIInsight.InsightType.CAPACITY,
                            severity=AIInsight.Severity.WARNING,
                            title=f"{bay.name} idle for {int(idle_hours)} hours",
                            description=f"{bay.name} has been idle since {last_completed.completed_at.strftime('%I:%M %p')}. Consider marketing express services or accepting walk-ins.",
                            data={
                                'bay_id': bay.id,
                                'bay_name': bay.name,
                                'idle_hours': round(idle_hours, 1),
                                'last_job': last_completed.job_number,
                                'estimated_lost_revenue': round(idle_hours * 200, 2)  # Estimated AED per hour
                            },
                            recommendations=[
                                'Market express diagnostics to fill idle time',
                                'Accept walk-in customers',
                                'Reallocate to pending jobs',
                                f'Potential revenue recovery: {int(idle_hours * 200)}-{int(idle_hours * 300)} AED'
                            ],
                            expires_at=now + timedelta(hours=2)
                        ))
        
        # Find idle technicians
        techs = User.objects.filter(
            tenant=self.tenant,
            role__name__in=['Technician', 'Senior Technician'],
            is_active=True
        )
        
        for tech in techs:
            # Check current assignments
            active_assignments = JobAssignment.objects.filter(
                job_card__tenant=self.tenant,
                technician=tech,
                status__in=['pending', 'in_progress']
            ).count()
            
            if active_assignments == 0:
                # Check production objective progress
                today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
                completed_today = JobAssignment.objects.filter(
                    job_card__tenant=self.tenant,
                    technician=tech,
                    status='completed',
                    completed_at__gte=today_start
                ).aggregate(
                    total_hours=Sum('actual_hours')
                )['total_hours'] or 0
                
                # Get technician's daily objective
                tech_profile = getattr(tech, 'technician_profile', None)
                daily_objective = getattr(tech_profile, 'daily_objective_hours', 5.5) if tech_profile else 5.5
                
                progress_pct = (completed_today / daily_objective * 100) if daily_objective > 0 else 0
                
                if progress_pct < 80:
                    insights.append(AIInsight(
                        tenant=self.tenant,
                        insight_type=AIInsight.InsightType.CAPACITY,
                        severity=AIInsight.Severity.INFO,
                        title=f"{tech.get_full_name()} available for assignment",
                        description=f"{tech.get_full_name()} has no active assignments and is at {int(progress_pct)}% of daily objective ({completed_today:.1f}/{daily_objective} hours).",
                        data={
                            'technician_id': tech.id,
                            'technician_name': tech.get_full_name(),
                            'completed_hours': round(completed_today, 2),
                            'objective_hours': daily_objective,
                            'progress_percentage': round(progress_pct, 1)
                        },
                        recommendations=[
                            'Assign pending jobs to this technician',
                            f'Needs {round(daily_objective - completed_today, 1)} more hours to meet objective',
                            'Check for any skill-matched pending jobs'
                        ],
                        expires_at=now + timedelta(hours=1)
                    ))
        
        return insights


class ProductionObjectiveInsightGenerator(InsightGenerator):
    """Generate insights about technician production objectives."""
    
    def generate(self) -> List[AIInsight]:
        """Analyze production objective performance."""
        insights = []
        now = timezone.now()
        
        # Check last 3 days performance for each technician
        techs = User.objects.filter(
            tenant=self.tenant,
            role__name__in=['Technician', 'Senior Technician'],
            is_active=True
        )
        
        for tech in techs:
            # Get last 3 days performance
            performances = []
            for i in range(3):
                day = (now - timedelta(days=i)).replace(hour=0, minute=0, second=0, microsecond=0)
                day_end = day + timedelta(days=1)
                
                completed_hours = JobAssignment.objects.filter(
                    job_card__tenant=self.tenant,
                    technician=tech,
                    status='completed',
                    completed_at__gte=day,
                    completed_at__lt=day_end
                ).aggregate(
                    total_hours=Sum('actual_hours')
                )['total_hours'] or 0
                
                tech_profile = getattr(tech, 'technician_profile', None)
                daily_objective = getattr(tech_profile, 'daily_objective_hours', 5.5) if tech_profile else 5.5
                
                progress_pct = (completed_hours / daily_objective * 100) if daily_objective > 0 else 0
                
                performances.append({
                    'date': day.strftime('%b %d'),
                    'hours': round(completed_hours, 1),
                    'objective': daily_objective,
                    'percentage': round(progress_pct, 1)
                })
            
            # Check if below objective for 3 consecutive days
            below_objective_count = sum(1 for p in performances if p['percentage'] < 100)
            
            if below_objective_count >= 3:
                avg_pct = sum(p['percentage'] for p in performances) / 3
                
                insights.append(AIInsight(
                    tenant=self.tenant,
                    insight_type=AIInsight.InsightType.PRODUCTION,
                    severity=AIInsight.Severity.CRITICAL,
                    title=f"{tech.get_full_name()} - 3 consecutive days below objective",
                    description=f"{tech.get_full_name()} has been below production objective for 3 consecutive days (avg: {int(avg_pct)}%).",
                    data={
                        'technician_id': tech.id,
                        'technician_name': tech.get_full_name(),
                        'performances': performances,
                        'average_percentage': round(avg_pct, 1),
                        'consecutive_days_below': below_objective_count
                    },
                    recommendations=[
                        'Schedule 1-on-1 meeting to discuss performance',
                        'Review job allocation - may be under-assigned',
                        'Check for equipment or parts delays',
                        'Consider job complexity vs time estimates',
                        'Evaluate training needs'
                    ],
                    expires_at=now + timedelta(days=1)
                ))
        
        return insights


class PromiseTimeInsightGenerator(InsightGenerator):
    """Generate insights about promise times and deadlines."""
    
    def generate(self) -> List[AIInsight]:
        """Analyze jobs approaching or past promise times."""
        insights = []
        now = timezone.now()
        
        # Find jobs approaching promise time (within 1 hour)
        approaching_jobs = JobCard.objects.filter(
            tenant=self.tenant,
            status__in=['in_progress', 'awaiting_parts'],
            promised_at__lte=now + timedelta(hours=1),
            promised_at__gte=now
        ).select_related('customer', 'vehicle')
        
        for job in approaching_jobs:
            time_remaining = (job.promised_at - now).total_seconds() / 60  # minutes
            
            insights.append(AIInsight(
                tenant=self.tenant,
                insight_type=AIInsight.InsightType.PROMISE_TIME,
                severity=AIInsight.Severity.WARNING,
                title=f"Job {job.job_number} approaching deadline",
                description=f"Job for {job.customer.name} due in {int(time_remaining)} minutes. Current status: {job.get_status_display()}.",
                data={
                    'job_id': job.id,
                    'job_number': job.job_number,
                    'customer_name': job.customer.name,
                    'customer_phone': job.customer.phone,
                    'vehicle': str(job.vehicle),
                    'promised_at': job.promised_at.isoformat(),
                    'time_remaining_minutes': int(time_remaining),
                    'current_status': job.status
                },
                recommendations=[
                    f'Contact customer: {job.customer.phone}',
                    'Provide status update',
                    'If delayed, offer options: wait or reschedule',
                    'Escalate to service advisor'
                ],
                expires_at=job.promised_at
            ))
        
        # Find overdue jobs
        overdue_jobs = JobCard.objects.filter(
            tenant=self.tenant,
            status__in=['in_progress', 'awaiting_parts', 'awaiting_approval'],
            promised_at__lt=now
        ).select_related('customer', 'vehicle')
        
        for job in overdue_jobs:
            time_overdue = (now - job.promised_at).total_seconds() / 60  # minutes
            
            insights.append(AIInsight(
                tenant=self.tenant,
                insight_type=AIInsight.InsightType.PROMISE_TIME,
                severity=AIInsight.Severity.CRITICAL,
                title=f"Job {job.job_number} OVERDUE by {int(time_overdue)} minutes",
                description=f"Job for {job.customer.name} is overdue. Customer may be waiting or expecting call.",
                data={
                    'job_id': job.id,
                    'job_number': job.job_number,
                    'customer_name': job.customer.name,
                    'customer_phone': job.customer.phone,
                    'vehicle': str(job.vehicle),
                    'promised_at': job.promised_at.isoformat(),
                    'time_overdue_minutes': int(time_overdue),
                    'current_status': job.status
                },
                recommendations=[
                    f'CALL CUSTOMER IMMEDIATELY: {job.customer.phone}',
                    'Apologize for delay',
                    'Provide revised completion time',
                    'Offer compensation if appropriate',
                    'Document reason for delay'
                ],
                expires_at=now + timedelta(hours=24)
            ))
        
        return insights


class RevenueInsightGenerator(InsightGenerator):
    """Generate revenue opportunity insights."""
    
    def generate(self) -> List[AIInsight]:
        """Analyze revenue and opportunities."""
        insights = []
        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Calculate today's revenue
        today_revenue = JobCard.objects.filter(
            tenant=self.tenant,
            status__in=['completed', 'invoiced'],
            completed_at__gte=today_start
        ).aggregate(
            total=Sum('final_amount')
        )['total'] or 0
        
        # Get daily target from workshop profile
        workshop_profile = getattr(self.tenant, 'workshop_profile', None)
        daily_target = getattr(workshop_profile, 'daily_revenue_target', 15000) if workshop_profile else 15000
        
        progress_pct = (today_revenue / daily_target * 100) if daily_target > 0 else 0
        
        if progress_pct < 80:
            # Calculate remaining capacity
            from apps.operations.models import Bay
            total_bays = Bay.objects.filter(tenant=self.tenant, is_active=True).count()
            occupied_bays = JobCard.objects.filter(
                tenant=self.tenant,
                status__in=['in_progress', 'paused'],
                bay__isnull=False
            ).count()
            
            free_bays = total_bays - occupied_bays
            
            # Estimate remaining capacity (hours until close)
            hours_remaining = 8 - now.hour if now.hour < 18 else 0
            estimated_capacity = free_bays * hours_remaining
            potential_revenue = estimated_capacity * 250  # AED per bay-hour
            
            insights.append(AIInsight(
                tenant=self.tenant,
                insight_type=AIInsight.InsightType.REVENUE,
                severity=AIInsight.Severity.WARNING,
                title=f"Revenue at {int(progress_pct)}% of daily target",
                description=f"Current revenue: {int(today_revenue)} AED ({int(progress_pct)}% of {int(daily_target)} AED target). {free_bays} bays available.",
                data={
                    'current_revenue': round(today_revenue, 2),
                    'daily_target': daily_target,
                    'progress_percentage': round(progress_pct, 1),
                    'gap': round(daily_target - today_revenue, 2),
                    'free_bays': free_bays,
                    'hours_remaining': hours_remaining,
                    'potential_revenue': round(potential_revenue, 2)
                },
                recommendations=[
                    f'Gap to target: {int(daily_target - today_revenue)} AED',
                    f'{free_bays} bays available, {hours_remaining}h remaining',
                    f'Potential: {int(potential_revenue)} AED if filled',
                    'Contact customers due for service',
                    'Accept walk-ins',
                    'Promote quick services (oil change, inspection)'
                ],
                expires_at=now + timedelta(hours=2)
            ))
        
        return insights


# QualityInsightGenerator - TBD when QualityCheck model is created
# class QualityInsightGenerator(InsightGenerator):
#     """Generate quality control insights."""
#     (Placeholder for future QC insights)


class RetentionInsightGenerator(InsightGenerator):
    """Generate customer retention insights."""
    
    def generate(self) -> List[AIInsight]:
        """Analyze customer retention."""
        insights = []
        now = timezone.now()
        six_months_ago = now - timedelta(days=180)
        
        # Find customers who haven't returned in 6+ months
        at_risk_customers = Customer.objects.filter(
            tenant=self.tenant,
            last_visit_date__lt=six_months_ago,
            last_visit_date__isnull=False
        ).count()
        
        if at_risk_customers > 0:
            # Estimate lost revenue
            avg_job_value = JobCard.objects.filter(
                tenant=self.tenant,
                status__in=['completed', 'invoiced']
            ).aggregate(
                avg=Avg('final_amount')
            )['avg'] or 500
            
            estimated_monthly_loss = at_risk_customers * (avg_job_value / 6)  # Assuming one visit per 6 months
            
            insights.append(AIInsight(
                tenant=self.tenant,
                insight_type=AIInsight.InsightType.RETENTION,
                severity=AIInsight.Severity.WARNING,
                title=f"{at_risk_customers} at-risk customers (6+ months no visit)",
                description=f"{at_risk_customers} customers haven't returned in 6+ months. Estimated monthly revenue loss: {int(estimated_monthly_loss)} AED.",
                data={
                    'at_risk_count': at_risk_customers,
                    'estimated_monthly_loss': round(estimated_monthly_loss, 2),
                    'avg_job_value': round(avg_job_value, 2)
                },
                recommendations=[
                    'Send "We miss you" campaign',
                    'Offer service reminder or discount',
                    'Review top 10 high-value customers to contact',
                    'Analyze reasons for customer churn'
                ],
                expires_at=now + timedelta(days=30)
            ))
        
        return insights
