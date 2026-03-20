"""
Celery Tasks for Operations Module

Handles background tasks like quote expiry, reminders, etc.
"""
from celery import shared_task
from django.utils import timezone
from django.db.models import Q
from datetime import timedelta
from .models import Quote
from apps.notifications.services import NotificationService


@shared_task
def expire_old_quotes():
    """
    Auto-expire quotes that have passed their valid_until date.
    Runs daily via Celery Beat.
    """
    now = timezone.now()
    
    # Find quotes that are sent but expired
    expired_quotes = Quote.objects.filter(
        status='sent',
        valid_until__lt=now
    )
    
    count = 0
    for quote in expired_quotes:
        quote.status = 'expired'
        quote.save(update_fields=['status', 'updated_at'])
        count += 1
    
    return f"Expired {count} quotes"


@shared_task
def send_quote_expiry_reminders():
    """
    Send reminders to customers for quotes expiring in 2 days.
    Runs daily via Celery Beat.
    """
    now = timezone.now()
    reminder_date = now + timedelta(days=2)
    
    # Find quotes expiring in 2 days that haven't been viewed
    expiring_quotes = Quote.objects.filter(
        status='sent',
        valid_until__date=reminder_date.date(),
        viewed_at__isnull=True
    )
    
    notification_service = NotificationService()
    sent_count = 0
    
    for quote in expiring_quotes:
        customer = quote.job.customer
        language = customer.preferred_language or 'en'
        method = customer.preferred_contact_method or 'email'
        
        # Send reminder
        try:
            result = notification_service.send_quote_notification(
                quote, 
                method=method, 
                language=language
            )
            if result.get('status') == 'sent':
                sent_count += 1
        except Exception as e:
            print(f"Failed to send reminder for quote {quote.quote_number}: {e}")
    
    return f"Sent {sent_count} reminders"


@shared_task
def cleanup_expired_approval_tokens():
    """
    Clear approval tokens that have expired.
    Runs weekly for security.
    """
    now = timezone.now()
    
    # Find quotes with expired tokens
    expired_tokens = Quote.objects.filter(
        Q(approval_token_expires__lt=now) | Q(status__in=['approved', 'rejected', 'expired']),
        approval_token__isnull=False
    )
    
    count = expired_tokens.update(
        approval_token=None,
        approval_token_expires=None
    )
    
    return f"Cleared {count} expired tokens"


@shared_task
def notify_quote_approved(quote_id):
    """
    Send notification when quote is approved.
    Called async from view.
    """
    try:
        quote = Quote.objects.get(id=quote_id)
        notification_service = NotificationService()
        notification_service.send_quote_approval_confirmation(quote)
        return f"Notification sent for quote {quote.quote_number}"
    except Quote.DoesNotExist:
        return f "Quote {quote_id} not found"
    except Exception as e:
        return f"Failed to send notification: {e}"
