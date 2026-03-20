"""Celery tasks for AI insights generation."""
from celery import shared_task
from django.utils import timezone
from datetime import timedelta

from apps.tenants.models import Tenant
from apps.ai.generators import (
    CapacityInsightGenerator,
    ProductionObjectiveInsightGenerator,
    PromiseTimeInsightGenerator,
    RevenueInsightGenerator,
    QualityInsightGenerator,
    RetentionInsightGenerator
)
from apps.ai.models import AIInsight


@shared_task
def generate_insights_for_tenant(tenant_id):
    """
    Generate all AI insights for a specific tenant.
    
    Args:
        tenant_id: ID of the tenant
    
    Returns:
        dict: Summary of generated insights
    """
    try:
        tenant = Tenant.objects.get(id=tenant_id)
    except Tenant.DoesNotExist:
        return {'error': f'Tenant {tenant_id} not found'}
    
    generators = [
        CapacityInsightGenerator(tenant),
        ProductionObjectiveInsightGenerator(tenant),
        PromiseTimeInsightGenerator(tenant),
        RevenueInsightGenerator(tenant),
        QualityInsightGenerator(tenant),
        RetentionInsightGenerator(tenant)
    ]
    
    results = {
        'tenant_id': tenant_id,
        'tenant_name': tenant.name,
        'generated_count': 0,
        'by_type': {}
    }
    
    for generator in generators:
        try:
            insights = generator.generate()
            
            for insight in insights:
                insight.save()
                results['generated_count'] += 1
                
                # Count by type
                insight_type = insight.insight_type
                if insight_type not in results['by_type']:
                    results['by_type'][insight_type] = 0
                results['by_type'][insight_type] += 1
        
        except Exception as e:
            results[f'{generator.__class__.__name__}_error'] = str(e)
    
    return results


@shared_task
def generate_insights_for_all_tenants():
    """
    Generate insights for all active tenants.
    
    Runs periodically (every 30 minutes recommended).
    """
    active_tenants = Tenant.objects.filter(is_active=True)
    
    results = {
        'timestamp': timezone.now().isoformat(),
        'total_tenants': active_tenants.count(),
        'processed': 0,
        'failed': 0,
        'total_insights': 0
    }
    
    for tenant in active_tenants:
        try:
            result = generate_insights_for_tenant(tenant.id)
            if 'error' in result:
                results['failed'] += 1
            else:
                results['processed'] += 1
                results['total_insights'] += result.get('generated_count', 0)
        except Exception as e:
            results['failed'] += 1
            results[f'tenant_{tenant.id}_error'] = str(e)
    
    return results


@shared_task
def cleanup_expired_insights():
    """
    Remove expired insights.
    
    Runs daily to clean up old insights that have passed their expiry date.
    """
    now = timezone.now()
    
    deleted_count = AIInsight.objects.filter(
        expires_at__lt=now
    ).delete()[0]
    
    return {
        'timestamp': now.isoformat(),
        'deleted_count': deleted_count
    }


@shared_task
def cleanup_old_query_logs():
    """
    Remove old AI query logs (older than 90 days).
    
    Runs weekly to keep database clean.
    """
    from apps.ai.models import AIQueryLog
    
    ninety_days_ago = timezone.now() - timedelta(days=90)
    
    deleted_count = AIQueryLog.objects.filter(
        created_at__lt=ninety_days_ago
    ).delete()[0]
    
    return {
        'timestamp': timezone.now().isoformat(),
        'deleted_count': deleted_count,
        'cutoff_date': ninety_days_ago.isoformat()
    }


@shared_task
def generate_daily_summary_insights():
    """
    Generate end-of-day summary insights for all tenants.
    
    Runs at end of business day (e.g., 6 PM).
    """
    from django.db.models import Sum, Avg, Count
    from apps.operations.models import JobCard
    
    active_tenants = Tenant.objects.filter(is_active=True)
    
    results = []
    
    for tenant in active_tenants:
        # Get today's performance
        today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        daily_stats = JobCard.objects.filter(
            tenant=tenant,
            completed_at__gte=today_start,
            status__in=['completed', 'invoiced']
        ).aggregate(
            total_jobs=Count('id'),
            total_revenue=Sum('final_amount'),
            avg_job_value=Avg('final_amount')
        )
        
        workshop_profile = getattr(tenant, 'workshop_profile', None)
        daily_target = getattr(workshop_profile, 'daily_revenue_target', 15000) if workshop_profile else 15000
        
        total_revenue = daily_stats['total_revenue'] or 0
        progress_pct = (total_revenue / daily_target * 100) if daily_target > 0 else 0
        
        # Create summary insight
        if progress_pct < 100:
            severity = 'warning' if progress_pct < 80 else 'info'
        else:
            severity = 'info'
        
        insight = AIInsight.objects.create(
            tenant=tenant,
            insight_type='revenue',
            severity=severity,
            title=f"Daily Summary: {int(progress_pct)}% of target achieved",
            description=f"Completed {daily_stats['total_jobs']} jobs today with {int(total_revenue)} AED revenue ({int(progress_pct)}% of {int(daily_target)} AED target).",
            data={
                'total_jobs': daily_stats['total_jobs'],
                'total_revenue': round(total_revenue, 2),
                'avg_job_value': round(daily_stats['avg_job_value'] or 0, 2),
                'daily_target': daily_target,
                'progress_percentage': round(progress_pct, 1),
                'gap': round(daily_target - total_revenue, 2)
            },
            recommendations=[
                "Review day's performance with team",
                'Identify bottlenecks or missed opportunities',
                'Plan for tomorrow based on trends'
            ],
            expires_at=timezone.now() + timedelta(days=1)
        )
        
        results.append({
            'tenant_id': tenant.id,
            'tenant_name': tenant.name,
            'insight_id': insight.id,
            'revenue': total_revenue,
            'target': daily_target,
            'progress': progress_pct
        })
    
    return {
        'timestamp': timezone.now().isoformat(),
        'tenants_processed': len(results),
        'summaries': results
    }
