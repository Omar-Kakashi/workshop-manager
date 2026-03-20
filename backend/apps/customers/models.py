"""
Customers Models - Phase 2

Customer management including individuals and companies.
Stored in tenant databases.
"""
import uuid
from datetime import datetime, timedelta
from django.db import models
from django.conf import settings
from django.utils import timezone


class Customer(models.Model):
    """
    Customer model for workshop clients.
    Supports both individual and company customers.
    """
    CUSTOMER_TYPE_CHOICES = [
        ('individual', 'Individual'),
        ('company', 'Company'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    customer_number = models.CharField(max_length=20, unique=True, editable=False)
    customer_type = models.CharField(
        max_length=20, 
        choices=CUSTOMER_TYPE_CHOICES, 
        default='individual'
    )
    
    # Personal / Contact Information
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20)
    phone_secondary = models.CharField(max_length=20, blank=True)
    
    # Gulf Adaptation Fields (regional support)
    title = models.CharField(
        max_length=50,
        blank=True,
        choices=[
            ('Mr', 'Mr'),
            ('Mrs', 'Mrs'),
            ('Ms', 'Ms'),
            ('Eng', 'Eng'),
            ('Dr', 'Dr'),
            ('Sheikh', 'Sheikh'),
            ('Hajji', 'Hajji'),
            ('', 'Other'),
        ]
    )
    father_name = models.CharField(max_length=100, blank=True)  # For Gulf countries ID verification
    
    # Company Information (for company type)
    company_name = models.CharField(max_length=200, blank=True)
    tax_id = models.CharField(max_length=50, blank=True)  # VAT number / Tax ID
    contact_person = models.CharField(max_length=200, blank=True)
    
    # Address
    address_line_1 = models.CharField(max_length=255, blank=True)
    address_line_2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, default='UAE')
    
    # Preferences
    preferred_language = models.CharField(max_length=5, default='en')
    preferred_contact_method = models.CharField(
        max_length=20,
        choices=[
            ('phone', 'Phone'),
            ('email', 'Email'),
            ('whatsapp', 'WhatsApp'),
            ('sms', 'SMS'),
        ],
        default='phone'
    )
    
    # Marketing
    accepts_marketing = models.BooleanField(default=False)
    referral_source = models.CharField(max_length=100, blank=True)
    
    # Internal Notes
    notes = models.TextField(blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    is_blacklisted = models.BooleanField(default=False)
    blacklist_reason = models.TextField(blank=True)
    
    # Portal Access
    has_portal_access = models.BooleanField(default=False)
    portal_user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='customer_profile'
    )
    
    # Corporate Account
    is_corporate_account = models.BooleanField(default=False)
    credit_limit = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    payment_terms_days = models.PositiveIntegerField(default=0)  # 0 = immediate
    
    # Audit
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_customers'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'customers_customer'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['customer_number']),
            models.Index(fields=['phone']),
            models.Index(fields=['email']),
            models.Index(fields=['company_name']),
        ]
    
    def __str__(self):
        if self.customer_type == 'company' and self.company_name:
            return f"{self.company_name} ({self.customer_number})"
        return f"{self.full_name} ({self.customer_number})"
    
    @property
    def full_name(self):
        """Return full name."""
        return f"{self.first_name} {self.last_name}".strip()
    
    @property
    def display_name(self):
        """Return display name based on customer type."""
        if self.customer_type == 'company' and self.company_name:
            return self.company_name
        return self.full_name
    
    def get_total_spent(self):
        """Calculate total amount spent by customer from approved quotes."""
        from operations.models import Quote
        total = 0
        try:
            # Sum totals from approved quotes for delivered jobs
            quotes = Quote.objects.filter(
                job__customer=self,
                status__in=['approved', 'partially_approved'],
                job__status='delivered'
            )
            for quote in quotes:
                total += quote.total
        except Exception:
            pass  # Finance module not implemented yet, return 0
        return total
    
    def get_visit_count(self):
        """Get total number of completed jobs for this customer."""
        return self.jobs.filter(status='delivered').count()
    
    def get_last_visit_date(self):
        """Get date of last visit (last delivered job)."""
        last_job = self.jobs.filter(status='delivered').order_by('-work_completed_at').first()
        return last_job.work_completed_at if last_job else None
    
    def get_retention_status(self):
        """Return retention status: 'active', 'at_risk', or 'inactive'."""
        last_visit = self.get_last_visit_date()
        if not last_visit:
            return 'inactive'
        
        months_since_visit = (timezone.now() - last_visit).days / 30
        if months_since_visit > 12:
            return 'inactive'
        elif months_since_visit > 6:
            return 'at_risk'
        else:
            return 'active'
    
    @property
    def is_retention_risk(self):
        """Check if customer is at risk of churn."""
        return self.get_retention_status() in ['at_risk', 'inactive']
    
    def save(self, *args, **kwargs):
        """Generate customer number on first save."""
        if not self.customer_number:
            self.customer_number = self._generate_customer_number()
        super().save(*args, **kwargs)
    
    def _generate_customer_number(self):
        """Generate unique customer number."""
        from django.utils import timezone
        year = timezone.now().year
        prefix = f"C{year}"
        
        # Get the last customer number for this year
        last_customer = Customer.objects.filter(
            customer_number__startswith=prefix
        ).order_by('-customer_number').first()
        
        if last_customer:
            try:
                last_num = int(last_customer.customer_number.split('-')[-1])
                new_num = last_num + 1
            except (ValueError, IndexError):
                new_num = 1
        else:
            new_num = 1
        
        return f"{prefix}-{new_num:05d}"


class CustomerNote(models.Model):
    """
    Notes attached to customers for internal tracking.
    """
    NOTE_TYPE_CHOICES = [
        ('general', 'General Note'),
        ('complaint', 'Complaint'),
        ('follow_up', 'Follow Up'),
        ('payment', 'Payment Related'),
        ('service', 'Service Related'),
        ('reminder', 'Reminder'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='customer_notes'
    )
    
    note_type = models.CharField(
        max_length=20,
        choices=NOTE_TYPE_CHOICES,
        default='general'
    )
    title = models.CharField(max_length=200, blank=True)
    content = models.TextField()
    
    # Follow-up
    is_follow_up_required = models.BooleanField(default=False)
    follow_up_date = models.DateField(null=True, blank=True)
    follow_up_completed = models.BooleanField(default=False)
    
    # Visibility
    is_pinned = models.BooleanField(default=False)
    is_private = models.BooleanField(default=False)  # Only visible to creator
    
    # Audit
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_customer_notes'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'customers_customer_note'
        ordering = ['-is_pinned', '-created_at']
    
    def __str__(self):
        return f"Note for {self.customer.display_name}: {self.title or self.note_type}"


class CustomerDocument(models.Model):
    """
    Documents attached to customers (ID, trade license, etc.).
    """
    DOCUMENT_TYPE_CHOICES = [
        ('id', 'ID Document'),
        ('trade_license', 'Trade License'),
        ('vat_certificate', 'VAT Certificate'),
        ('contract', 'Contract'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='documents'
    )
    
    document_type = models.CharField(
        max_length=20,
        choices=DOCUMENT_TYPE_CHOICES,
        default='other'
    )
    name = models.CharField(max_length=200)
    file_url = models.URLField()
    file_size = models.PositiveIntegerField(default=0)  # in bytes
    mime_type = models.CharField(max_length=100, blank=True)
    
    # Expiry tracking
    expiry_date = models.DateField(null=True, blank=True)
    expiry_reminder_sent = models.BooleanField(default=False)
    
    # Audit
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'customers_customer_document'
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.name} ({self.customer.display_name})"


class CustomerRetentionTracking(models.Model):
    """
    Track customer retention metrics for marketing and retention campaigns.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    customer = models.OneToOneField(
        Customer,
        on_delete=models.CASCADE,
        related_name='retention_tracking'
    )
    vehicle = models.ForeignKey(
        'vehicles.Vehicle',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='retention_tracking'
    )
    
    # Tracking metrics
    last_visit_date = models.DateField(null=True, blank=True)
    visits_last_12_months = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=False)  # True if visited within 12 months
    
    # Service predictions
    next_service_due = models.DateField(null=True, blank=True)
    
    # Reminders
    reminder_sent_at = models.DateTimeField(null=True, blank=True)
    
    # Audit
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'customers_customer_retention_tracking'
        verbose_name = 'Customer Retention Tracking'
        verbose_name_plural = 'Customer Retention Tracking'
    
    def __str__(self):
        return f"Retention: {self.customer.display_name} - Status: {self.get_status_display()}"
    
    def get_status_display(self):
        """Get retention status display."""
        if self.is_active:
            return 'Active'
        elif (timezone.now() - (self.last_visit_date or timezone.now())).days < 180:
            return 'At Risk'
        return 'Inactive'
    
    def update_metrics(self):
        """Update retention metrics from job history."""
        from django.utils import timezone
        now = timezone.now()
        
        # Get visit count in last 12 months
        last_year = now - timedelta(days=365)
        jobs = self.customer.jobs.filter(
            status='delivered',
            work_completed_at__gte=last_year
        )
        self.visits_last_12_months = jobs.count()
        
        # Get last visit date
        last_job = self.customer.jobs.filter(status='delivered').order_by('-work_completed_at').first()
        if last_job:
            self.last_visit_date = last_job.work_completed_at.date()
        
        # Check if active (visited in last 12 months)
        self.is_active = self.visits_last_12_months > 0
        
        self.save()

