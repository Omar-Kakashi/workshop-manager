"""
Notification Services - Phase 2 Quote Integration

Handles sending notifications via WhatsApp, SMS, and Email.
"""
from django.conf import settings
from django.template.loader import render_to_string
from django.core.mail import EmailMultiAlternatives
import requests


class NotificationService:
    """Service for sending notifications to customers."""
    
    def __init__(self):
        self.whatsapp_enabled = getattr(settings, 'WHATSAPP_ENABLED', False)
        self.sms_enabled = getattr(settings, 'SMS_ENABLED', False)
        self.email_enabled = getattr(settings, 'EMAIL_ENABLED', True)
    
    def send_quote_notification(self, quote, method='whatsapp', language='en'):
        """
        Send quote approval request to customer.
        
        Args:
            quote: Quote instance
            method: 'whatsapp', 'sms', or 'email'
            language: 'en' or 'ar'
        """
        customer = quote.job.customer
        
        # Generate approval link
        site_url = getattr(settings, 'SITE_URL', 'http://localhost:3000')
        approval_link = f"{site_url}/quote-approval/{quote.approval_token}"
        
        # Prepare data
        data = {
            'customer_name': customer.display_name,
            'quote_number': quote.quote_number,
            'job_number': quote.job.job_number,
            'vehicle': f"{quote.job.vehicle.year} {quote.job.vehicle.make} {quote.job.vehicle.model}",
            'total': f"{quote.total:.2f}",
            'currency': getattr(settings, 'DEFAULT_CURRENCY', 'AED'),
            'valid_until': quote.valid_until.strftime('%d/%m/%Y') if quote.valid_until else 'N/A',
            'approval_link': approval_link,
            'language': language
        }
        
        if method == 'whatsapp':
            return self.send_whatsapp_quote(customer.phone, data)
        elif method == 'sms':
            return self.send_sms_quote(customer.phone, data)
        elif method == 'email':
            return self.send_email_quote(customer.email, data)
    
    def send_whatsapp_quote(self, phone, data):
        """Send quote via WhatsApp using Twilio or similar."""
        if not self.whatsapp_enabled:
            return {'status': 'skipped', 'reason': 'WhatsApp not enabled'}
        
        # Template for WhatsApp message
        if data['language'] == 'ar':
            message = f"""
مرحباً {data['customer_name']}،

تم إعداد عرض السعر لمركبتك {data['vehicle']}

رقم العرض: {data['quote_number']}
رقم الطلب: {data['job_number']}
المبلغ الإجمالي: {data['total']} {data['currency']}
صالح حتى: {data['valid_until']}

للموافقة على العرض، الرجاء النقر على الرابط التالي:
{data['approval_link']}

شكراً لثقتكم بنا.
"""
        else:
            message = f"""
Hello {data['customer_name']},

Your quote is ready for {data['vehicle']}

Quote #: {data['quote_number']}
Job #: {data['job_number']}
Total: {data['currency']} {data['total']}
Valid Until: {data['valid_until']}

To approve your quote, please click:
{data['approval_link']}

Thank you for choosing us!
"""
        
        # TODO: Integrate with Twilio WhatsApp API
        # For now, just log
        print(f"[WhatsApp] Sending to {phone}: {message[:100]}...")
        
        return {
            'status': 'sent',
            'channel': 'whatsapp',
            'to': phone,
            'message_preview': message[:100]
        }
    
    def send_sms_quote(self, phone, data):
        """Send quote via SMS."""
        if not self.sms_enabled:
            return {'status': 'skipped', 'reason': 'SMS not enabled'}
        
        # Short message for SMS
        if data['language'] == 'ar':
            message = f"""عرض السعر {data['quote_number']} جاهز. المبلغ: {data['total']} {data['currency']}. للموافقة: {data['approval_link']}"""
        else:
            message = f"""Quote {data['quote_number']} ready. Total: {data['currency']} {data['total']}. Approve: {data['approval_link']}"""
        
        # TODO: Integrate with SMS gateway (Twilio, AWS SNS, etc.)
        print(f"[SMS] Sending to {phone}: {message}")
        
        return {
            'status': 'sent',
            'channel': 'sms',
            'to': phone,
            'message': message
        }
    
    def send_email_quote(self, email, data):
        """Send quote via email with HTML template."""
        if not self.email_enabled or not email:
            return {'status': 'skipped', 'reason': 'Email not configured or no email provided'}
        
        # Email subject
        subject = f"Quote #{data['quote_number']} - {data['vehicle']}" if data['language'] == 'en' else f"عرض السعر #{data['quote_number']} - {data['vehicle']}"
        
        # HTML content
        html_content = f"""
<!DOCTYPE html>
<html lang="{data['language']}" dir="{'rtl' if data['language'] == 'ar' else 'ltr'}">
<head>
    <meta charset="UTF-8">
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background: #3B82F6; color: white; padding: 20px; text-align: center; }}
        .content {{ background: #f9fafb; padding: 20px; margin: 20px 0; }}
        .button {{ background: #10B981; color: white; padding: 15px 30px; text-decoration: none; display: inline-block; border-radius: 5px; margin: 20px 0; }}
        .footer {{ text-align: center; color: #6b7280; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>{"عرض السعر جاهز" if data['language'] == 'ar' else "Your Quote is Ready"}</h1>
    </div>
    <div class="content">
        <p>{"مرحباً" if data['language'] == 'ar' else "Hello"} {data['customer_name']},</p>
        <p>{"تم إعداد عرض السعر لمركبتك" if data['language'] == 'ar' else "Your quote for"} {data['vehicle']} {"جاهز" if data['language'] == 'ar' else "is ready"}.</p>
        
        <table style="width: 100%; margin: 20px 0;">
            <tr><td><strong>{"رقم العرض" if data['language'] == 'ar' else "Quote Number"}:</strong></td><td>{data['quote_number']}</td></tr>
            <tr><td><strong>{"رقم الطلب" if data['language'] == 'ar' else "Job Number"}:</strong></td><td>{data['job_number']}</td></tr>
            <tr><td><strong>{"المبلغ الإجمالي" if data['language'] == 'ar' else "Total Amount"}:</strong></td><td>{data['currency']} {data['total']}</td></tr>
            <tr><td><strong>{"صالح حتى" if data['language'] == 'ar' else "Valid Until"}:</strong></td><td>{data['valid_until']}</td></tr>
        </table>
        
        <div style="text-align: center;">
            <a href="{data['approval_link']}" class="button">
                {"عرض والموافقة على العرض" if data['language'] == 'ar' else "View & Approve Quote"}
            </a>
        </div>
    </div>
    <div class="footer">
        <p>{"شكراً لثقتكم بنا" if data['language'] == 'ar' else "Thank you for choosing us!"}</p>
    </div>
</body>
</html>
"""
        
        # Plain text fallback
        text_content = f"""
{data['customer_name']},

Your quote #{data['quote_number']} for {data['vehicle']} is ready.

Total: {data['currency']} {data['total']}
Valid Until: {data['valid_until']}

To approve, visit: {data['approval_link']}

Thank you!
"""
        
        try:
            msg = EmailMultiAlternatives(
                subject=subject,
                body=text_content,
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@workshop.com'),
                to=[email]
            )
            msg.attach_alternative(html_content, "text/html")
            msg.send()
            
            return {
                'status': 'sent',
                'channel': 'email',
                'to': email
            }
        except Exception as e:
            return {
                'status': 'failed',
                'channel': 'email',
                'error': str(e)
            }
    
    def send_quote_approval_confirmation(self, quote):
        """Send confirmation after customer approves quote."""
        customer = quote.job.customer
        language = customer.preferred_language or 'en'
        
        if customer.preferred_contact_method == 'whatsapp':
            self._send_approval_whatsapp(customer.phone, quote, language)
        elif customer.preferred_contact_method == 'sms':
            self._send_approval_sms(customer.phone, quote, language)
        elif customer.preferred_contact_method == 'email':
            self._send_approval_email(customer.email, quote, language)
    
    def _send_approval_whatsapp(self, phone, quote, language):
        """Send approval confirmation via WhatsApp."""
        if language == 'ar':
            message = f"شكراً! تم استلام موافقتك على العرض {quote.quote_number}. سنبدأ العمل قريباً."
        else:
            message = f"Thank you! Your approval for quote {quote.quote_number} has been received. Work will begin shortly."
        
        print(f"[WhatsApp Confirmation] {phone}: {message}")
        return {'status': 'sent'}
    
    def _send_approval_sms(self, phone, quote, language):
        """Send approval confirmation via SMS."""
        if language == 'ar':
            message = f"تم استلام موافقتك على {quote.quote_number}"
        else:
            message = f"Approval received for {quote.quote_number}"
        
        print(f"[SMS Confirmation] {phone}: {message}")
        return {'status': 'sent'}
    
    def _send_approval_email(self, email, quote, language):
        """Send approval confirmation via email."""
        subject = f"Quote Approved - {quote.quote_number}" if language == 'en' else f"تم الموافقة - {quote.quote_number}"
        message = f"Your quote {quote.quote_number} has been approved. Work will begin shortly."
        
        try:
            msg = EmailMultiAlternatives(
                subject=subject,
                body=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[email]
            )
            msg.send()
            return {'status': 'sent'}
        except Exception as e:
            return {'status': 'failed', 'error': str(e)}


# Convenience function
def send_quote_notification(quote, method=None, language=None):
    """
    Send quote notification to customer.
    
    Args:
        quote: Quote instance
        method: Override customer's preferred method (whatsapp/sms/email)
        language: Override customer's preferred language (en/ar)
    """
    service = NotificationService()
    customer = quote.job.customer
    
    # Use customer preferences if not overridden
    if not method:
        method = customer.preferred_contact_method or 'email'
    if not language:
        language = customer.preferred_language or 'en'
    
    return service.send_quote_notification(quote, method, language)
