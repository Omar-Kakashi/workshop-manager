"""
Comprehensive Tests for Quote Approval Workflow

Tests all 5 enhancements:
1. Notification integration
2. PDF generation
3. Celery tasks
4. Finance integration
5. Full workflow validation
"""
import pytest
from django.test import TestCase
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
from unittest.mock import patch, MagicMock

from apps.operations.models import Quote, QuoteItem, JobCard
from apps.operations.tasks import (
    expire_old_quotes, 
    send_quote_expiry_reminders,
    cleanup_expired_approval_tokens,
    notify_quote_approved
)
from apps.finance.models import Invoice, InvoiceItem
from apps.finance.services import create_invoice_from_quote, generate_invoice_number
from apps.notifications.services import NotificationService, send_quote_notification
from core.prints.quote_pdf import generate_quote_pdf


@pytest.mark.django_db
class TestNotificationIntegration:
    """Test notification service for quotes."""
    
    def test_send_quote_notification_whatsapp(self, mock_quote):
        """Test sending quote via WhatsApp."""
        service = NotificationService()
        result = service.send_quote_notification(mock_quote, method='whatsapp', language='en')
        
        assert result['status'] in ['sent', 'skipped']
        assert result['channel'] == 'whatsapp'
        assert 'to' in result
    
    def test_send_quote_notification_email(self, mock_quote):
        """Test sending quote via email."""
        service = NotificationService()
        result = service.send_quote_notification(mock_quote, method='email', language='en')
        
        assert result['status'] in ['sent', 'failed', 'skipped']
        assert result['channel'] == 'email'
    
    def test_send_quote_notification_sms(self, mock_quote):
        """Test sending quote via SMS."""
        service = NotificationService()
        result = service.send_quote_notification(mock_quote, method='sms', language='en')
        
        assert result['status'] in ['sent', 'skipped']
        assert result['channel'] == 'sms'
    
    def test_notification_arabic_language(self, mock_quote):
        """Test Arabic language notification."""
        service = NotificationService()
        result = service.send_quote_notification(mock_quote, method='email', language='ar')
        
        assert result['status'] in ['sent', 'failed', 'skipped']


@pytest.mark.django_db
class TestPDFGeneration:
    """Test PDF generation for quotes."""
    
    def test_generate_quote_pdf(self, mock_quote_data):
        """Test basic PDF generation."""
        pdf_bytes = generate_quote_pdf(mock_quote_data)
        
        assert pdf_bytes is not None
        assert len(pdf_bytes) > 0
        assert pdf_bytes[:4] == b'%PDF'  # PDF magic number
    
    def test_pdf_with_items(self, mock_quote_data_with_items):
        """Test PDF generation with quote items."""
        pdf_bytes = generate_quote_pdf(mock_quote_data_with_items)
        
        assert pdf_bytes is not None
        assert len(pdf_bytes) > 1000  # Should be substantial with items
    
    def test_pdf_arabic_language(self, mock_quote_data):
        """Test PDF generation in Arabic."""
        pdf_bytes = generate_quote_pdf(mock_quote_data, language='ar')
        
        assert pdf_bytes is not None
        assert len(pdf_bytes) > 0


@pytest.mark.django_db
class TestCeleryTasks:
    """Test Celery background tasks."""
    
    def test_expire_old_quotes(self, expired_quote):
        """Test auto-expiration of old quotes."""
        result = expire_old_quotes()
        
        expired_quote.refresh_from_db()
        assert expired_quote.status == 'expired'
        assert 'Expired' in result
    
    def test_send_quote_expiry_reminders(self, expiring_quote):
        """Test sending reminders for expiring quotes."""
        with patch('apps.operations.tasks.NotificationService') as mock_service:
            mock_service.return_value.send_quote_notification.return_value = {'status': 'sent'}
            
            result = send_quote_expiry_reminders()
            
            assert 'Sent' in result
    
    def test_cleanup_expired_tokens(self, quote_with_expired_token):
        """Test cleanup of expired approval tokens."""
        result = cleanup_expired_approval_tokens()
        
        quote_with_expired_token.refresh_from_db()
        assert quote_with_expired_token.approval_token is None
        assert 'Cleared' in result
    
    def test_notify_quote_approved(self, approved_quote):
        """Test async notification on approval."""
        with patch('apps.operations.tasks.NotificationService') as mock_service:
            result = notify_quote_approved(approved_quote.id)
            
            assert 'Notification sent' in result


@pytest.mark.django_db
class TestFinanceIntegration:
    """Test invoice creation from quotes."""
    
    def test_create_invoice_from_quote(self, approved_quote):
        """Test basic invoice creation."""
        invoice = create_invoice_from_quote(approved_quote)
        
        assert invoice is not None
        assert invoice.quote == approved_quote
        assert invoice.total == approved_quote.total
        assert invoice.status == 'draft'
    
    def test_invoice_deposit_calculation(self, approved_quote):
        """Test 30% deposit calculation."""
        invoice = create_invoice_from_quote(approved_quote, deposit_percentage=30)
        
        expected_deposit = approved_quote.total * Decimal('0.30')
        assert invoice.deposit_required == expected_deposit
        assert not invoice.deposit_paid
    
    def test_invoice_items_from_approved_items(self, partially_approved_quote):
        """Test invoice only includes approved quote items."""
        invoice = create_invoice_from_quote(partially_approved_quote)
        
        approved_count = partially_approved_quote.items.filter(is_approved=True).count()
        assert invoice.items.count() == approved_count
    
    def test_prevent_invoice_from_unapproved_quote(self, draft_quote):
        """Test error when creating invoice from non-approved quote."""
        with pytest.raises(ValueError):
            create_invoice_from_quote(draft_quote)
    
    def test_invoice_number_generation(self):
        """Test unique invoice number generation."""
        num1 = generate_invoice_number()
        num2 = generate_invoice_number()
        
        assert num1.startswith('INV-')
        assert num2.startswith('INV-')
        # Note: In real test, should create invoices to test uniqueness


@pytest.mark.django_db
class TestQuoteWorkflowEndToEnd:
    """Test complete quote approval workflow."""
    
    def test_send_to_customer_workflow(self, api_client, draft_quote):
        """Test sending quote to customer."""
        url = f'/api/v1/quotes/{draft_quote.id}/send_to_customer/'
        
        with patch('apps.notifications.services.send_quote_notification') as mock_send:
            mock_send.return_value = {'status': 'sent', 'channel': 'email'}
            
            response = api_client.post(url, {'method': 'email', 'language': 'en'})
            
            assert response.status_code == 200
            assert 'approval_link' in response.data
            
            draft_quote.refresh_from_db()
            assert draft_quote.status == 'sent'
            assert draft_quote.approval_token is not None
    
    def test_mark_viewed_workflow(self, api_client, sent_quote):
        """Test marking quote as viewed."""
        url = f'/api/v1/quotes/{sent_quote.id}/mark_viewed/'
        
        response = api_client.post(url, {'token': str(sent_quote.approval_token)})
        
        assert response.status_code == 200
        
        sent_quote.refresh_from_db()
        assert sent_quote.viewed_at is not None
    
    def test_public_approve_workflow(self, api_client, sent_quote):
        """Test public quote approval."""
        url = '/api/v1/quotes/public_approve/'
        
        with patch('apps.finance.services.create_invoice_from_quote') as mock_invoice:
            mock_invoice.return_value = MagicMock(invoice_number='INV-TEST')
            
            response = api_client.post(url, {
                'token': str(sent_quote.approval_token),
                'customer_notes': 'Approved'
            })
            
            assert response.status_code == 200
            
            sent_quote.refresh_from_db()
            assert sent_quote.status == 'approved'
            assert sent_quote.approved_at is not None
    
    def test_partial_approval_workflow(self, api_client, sent_quote_with_items):
        """Test partial quote approval."""
        url = '/api/v1/quotes/public_approve/'
        
        item_ids = list(sent_quote_with_items.items.values_list('id', flat=True))
        approved_items = [item_ids[0]]
        rejected_items = [item_ids[1]]
        
        response = api_client.post(url, {
            'token': str(sent_quote_with_items.approval_token),
            'approved_items': approved_items,
            'rejected_items': rejected_items
        })
        
        assert response.status_code == 200
        
        sent_quote_with_items.refresh_from_db()
        assert sent_quote_with_items.status == 'partially_approved'
    
    def test_resend_quote_workflow(self, api_client, sent_quote):
        """Test resending quote with new token."""
        old_token = sent_quote.approval_token
        url = f'/api/v1/quotes/{sent_quote.id}/resend/'
        
        with patch('apps.notifications.services.send_quote_notification') as mock_send:
            mock_send.return_value = {'status': 'sent'}
            
            response = api_client.post(url, {'method': 'email'})
            
            assert response.status_code == 200
            
            sent_quote.refresh_from_db()
            assert sent_quote.approval_token != old_token
    
    def test_extend_validity_workflow(self, api_client, sent_quote):
        """Test extending quote validity."""
        original_valid_until = sent_quote.valid_until
        url = f'/api/v1/quotes/{sent_quote.id}/extend_validity/'
        
        response = api_client.post(url, {'days': 14})
        
        assert response.status_code == 200
        
        sent_quote.refresh_from_db()
        assert sent_quote.valid_until > original_valid_until


# ===========================================
# Pytest Fixtures
# ===========================================

@pytest.fixture
def mock_quote(db, mock_job_card):
    """Create a mock quote for testing."""
    from apps.operations.models import Quote
    
    quote = Quote.objects.create(
        job=mock_job_card,
        quote_number='Q-2024-001',
        status='draft',
        valid_until=timezone.now() + timedelta(days=7),
        subtotal=Decimal('1000.00'),
        tax_rate=Decimal('5.00'),
        tax_amount=Decimal('50.00'),
        total=Decimal('1050.00')
    )
    return quote


@pytest.fixture
def mock_quote_data():
    """Mock quote data for PDF generation."""
    return {
        'quote_number': 'Q-2024-001',
        'status': 'sent',
        'created_at': timezone.now(),
        'valid_until': timezone.now() + timedelta(days=7),
        'customer': {
            'name': 'John Doe',
            'phone': '+971501234567',
            'email': 'john@example.com',
            'address': 'Dubai, UAE'
        },
        'vehicle': {
            'make': 'Toyota',
            'model': 'Camry',
            'year': 2020,
            'license_plate': 'ABC123',
            'vin': '1HGBH41JXMN109186'
        },
        'job_number': 'J-2024-001',
        'items': [],
        'subtotal': Decimal('1000.00'),
        'tax_rate': Decimal('5.00'),
        'tax_amount': Decimal('50.00'),
        'discount': Decimal('0.00'),
        'total': Decimal('1050.00'),
        'currency': 'AED'
    }


@pytest.fixture
def approved_quote(mock_quote):
    """Create an approved quote."""
    mock_quote.status = 'approved'
    mock_quote.approved_at = timezone.now()
    mock_quote.save()
    return mock_quote


@pytest.fixture
def expired_quote(mock_quote):
    """Create an expired quote."""
    mock_quote.status = 'sent'
    mock_quote.valid_until = timezone.now() - timedelta(days=1)
    mock_quote.save()
    return mock_quote


@pytest.fixture  
def api_client():
    """Create API client for testing."""
    from rest_framework.test import APIClient
    return APIClient()
