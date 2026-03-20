"""
Operations Models - Phase 2

Core workshop operations: Job cards, Inspections, Quotes, 
Quality Control, Bay Management, Time Tracking.
"""
import uuid
from datetime import datetime
from decimal import Decimal
from django.db import models
from django.conf import settings
from django.utils import timezone


# =============================================================================
# SERVICE CATEGORIES & TYPES
# =============================================================================

class ServiceCategory(models.Model):
    """
    Service categories (Mechanical, Electrical, Body, etc.)
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    name_ar = models.CharField(max_length=100, blank=True)  # Arabic name
    code = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)
    
    icon = models.CharField(max_length=50, blank=True)  # Icon name/code
    color = models.CharField(max_length=7, default='#3B82F6')  # Hex color
    
    is_active = models.BooleanField(default=True)
    sequence_order = models.PositiveIntegerField(default=0)
    sort_order = models.PositiveIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'operations_service_category'
        ordering = ['sort_order', 'name']
        verbose_name_plural = 'Service Categories'
    
    def __str__(self):
        return self.name


class ServiceType(models.Model):
    """
    Specific service types within categories.
    """
    RATE_TYPE_CHOICES = [
        ('flat', 'Flat Rate'),
        ('hourly', 'Hourly Rate'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.CASCADE,
        related_name='service_types'
    )
    
    name = models.CharField(max_length=200)
    name_ar = models.CharField(max_length=200, blank=True)
    code = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)
    
    # Default pricing
    default_duration_hours = models.DecimalField(max_digits=5, decimal_places=2, default=1.0)
    flat_rate_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    default_hours = models.DecimalField(max_digits=5, decimal_places=2, default=1.0)
    default_rate_type = models.CharField(
        max_length=10,
        choices=RATE_TYPE_CHOICES,
        default='flat'
    )
    default_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Requirements
    requires_inspection = models.BooleanField(default=True)
    requires_road_test = models.BooleanField(default=False)
    skill_required = models.CharField(max_length=100, blank=True)
    
    is_active = models.BooleanField(default=True)
    sequence_order = models.PositiveIntegerField(default=0)
    sort_order = models.PositiveIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'operations_service_type'
        ordering = ['category', 'sort_order', 'name']
    
    def __str__(self):
        return f"{self.category.name} - {self.name}"


# =============================================================================
# BAY MANAGEMENT
# =============================================================================

class BayType(models.Model):
    """
    Types of bays (Lift, Paint Booth, Body Bay, etc.)
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    name_ar = models.CharField(max_length=100, blank=True)
    code = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)
    
    icon = models.CharField(max_length=50, blank=True)
    color = models.CharField(max_length=7, default='#6B7280')
    
    # Capabilities this bay type has
    capabilities = models.JSONField(default=list)  # e.g., ['mechanical', 'electrical']
    
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'operations_bay_type'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Bay(models.Model):
    """
    Physical workshop bays/lifts.
    """
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('occupied', 'Occupied'),
        ('reserved', 'Reserved'),
        ('maintenance', 'Maintenance'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)  # e.g., "L1", "PB1"
    
    bay_type = models.ForeignKey(
        BayType,
        on_delete=models.PROTECT,
        related_name='bays'
    )
    
    # Location within workshop
    description = models.TextField(blank=True)
    location = models.CharField(max_length=200, blank=True)
    capacity = models.PositiveIntegerField(default=1)
    
    # Additional capabilities beyond bay type
    additional_capabilities = models.JSONField(default=list)
    
    # Status
    is_active = models.BooleanField(default=True)
    is_available = models.BooleanField(default=True)
    out_of_service = models.BooleanField(default=False)
    out_of_service_reason = models.TextField(blank=True)
    out_of_service_until = models.DateTimeField(null=True, blank=True)
    current_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    current_job = models.ForeignKey(
        'JobCard',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='current_bay_jobs'
    )
    
    # Display
    sequence_order = models.PositiveIntegerField(default=0)
    sort_order = models.PositiveIntegerField(default=0)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'operations_bay'
        ordering = ['sort_order', 'code']
    
    def __str__(self):
        return f"{self.name} ({self.code})"
    
    @property
    def capabilities(self):
        """Combined capabilities from bay type and additional."""
        return list(set(self.bay_type.capabilities + self.additional_capabilities))
    
    @property
    def is_operational(self):
        """Check if bay is operational (not out of service)."""
        return not self.out_of_service
    
    def get_current_job(self):
        """Get the job currently in this bay."""
        assignment = self.bay_assignments.filter(
            status='active'
        ).select_related('job').first()
        return assignment.job if assignment else None


# =============================================================================
# JOB CARDS
# =============================================================================

class JobCard(models.Model):
    """
    Main job card model - core of workshop operations.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('checked_in', 'Checked In'),
        ('pre_inspection', 'Pre-Inspection'),
        ('quote_sent', 'Quote Sent'),
        ('waiting_approval', 'Waiting Approval'),
        ('approved', 'Approved'),
        ('parts_ordering', 'Ordering Parts'),
        ('in_progress', 'In Progress'),
        ('work_completed', 'Work Completed'),
        ('quality_check', 'Quality Check'),
        ('ready', 'Ready for Pickup'),
        ('delivered', 'Delivered'),
        ('on_hold', 'On Hold'),
        ('waiting_parts', 'Waiting for Parts'),
        ('cancelled', 'Cancelled'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    
    DEPARTMENT_CHOICES = [
        ('receipt', 'Receipt'),
        ('workshop', 'Workshop'),
        ('qc', 'Quality Control'),
    ]
    
    FUEL_LEVEL_CHOICES = [
        ('empty', 'Empty'),
        ('quarter', '1/4'),
        ('half', '1/2'),
        ('three_quarter', '3/4'),
        ('full', 'Full'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job_number = models.CharField(max_length=20, unique=True, editable=False)
    
    # Relations
    vehicle = models.ForeignKey(
        'vehicles.Vehicle',
        on_delete=models.PROTECT,
        related_name='jobs'
    )
    customer = models.ForeignKey(
        'customers.Customer',
        on_delete=models.PROTECT,
        related_name='jobs'
    )
    
    # Status & Priority
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    department = models.CharField(max_length=20, choices=DEPARTMENT_CHOICES, default='receipt')
    
    # Service Category
    service_category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='jobs'
    )
    service_type = models.ForeignKey(
        ServiceType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='jobs'
    )
    
    # Customer Input
    customer_complaint = models.TextField(blank=True, help_text="Customer's description of the issue")
    customer_request = models.TextField(blank=True, help_text="What customer wants done")
    
    # Technician Assessment
    diagnosis = models.TextField(blank=True)
    technician_diagnosis = models.TextField(blank=True)
    technician_recommendations = models.TextField(blank=True)
    
    # Vehicle State at Check-in
    current_mileage_in = models.PositiveIntegerField(null=True, blank=True)
    current_mileage_out = models.PositiveIntegerField(null=True, blank=True)
    mileage_in = models.PositiveIntegerField(null=True, blank=True)
    mileage_out = models.PositiveIntegerField(null=True, blank=True)
    fuel_level_in = models.CharField(max_length=20, choices=FUEL_LEVEL_CHOICES, blank=True)
    fuel_level_out = models.CharField(max_length=20, choices=FUEL_LEVEL_CHOICES, blank=True)
    
    # Valuables Declaration
    valuables_declaration = models.TextField(blank=True)
    valuables_photo_url = models.URLField(blank=True)
    
    # Time Estimates
    estimated_hours = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    actual_hours = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    
    # Dates
    estimated_completion = models.DateTimeField(null=True, blank=True)
    promised_date = models.DateTimeField(null=True, blank=True)
    actual_completion = models.DateTimeField(null=True, blank=True)
    
    # Bay Assignment
    assigned_bay = models.ForeignKey(
        Bay,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_jobs'
    )
    
    # Options
    requires_inspection = models.BooleanField(default=True)
    inspection_type = models.CharField(
        max_length=30,
        choices=[
            ('quick_36', '36-Point Quick Check'),
            ('comprehensive_360', '360-Point Comprehensive'),
            ('custom', 'Custom')
        ],
        default='quick_36'
    )
    inspection_completed = models.BooleanField(default=False)
    skip_inspection = models.BooleanField(default=False)
    requires_road_test = models.BooleanField(default=False)
    road_test_completed = models.BooleanField(default=False)
    road_test_notes = models.TextField(blank=True)
    is_warranty_job = models.BooleanField(default=False)
    is_warranty_work = models.BooleanField(default=False)
    warranty_reference = models.CharField(max_length=100, blank=True)
    warranty_notes = models.TextField(blank=True)
    is_insurance_job = models.BooleanField(default=False)
    is_insurance_claim = models.BooleanField(default=False)
    insurance_company = models.CharField(max_length=200, blank=True)
    
    # Insurance Details
    insurance_claim_number = models.CharField(max_length=100, blank=True)
    insurance_approval_number = models.CharField(max_length=100, blank=True)
    insurance_approved_amount = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )
    
    # Customer Signature
    customer_signature = models.TextField(blank=True)  # Base64 or URL
    customer_signed_at = models.DateTimeField(null=True, blank=True)
    
    # Delivery
    delivery_signature = models.TextField(blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    delivered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='delivered_jobs'
    )
    
    # On Hold
    on_hold_reason = models.TextField(blank=True)
    on_hold_at = models.DateTimeField(null=True, blank=True)
    
    # Cancellation
    cancelled_reason = models.TextField(blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancelled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='cancelled_jobs'
    )
    
    # Internal Notes
    internal_notes = models.TextField(blank=True)
    
    # Staff Assignments
    assigned_technicians = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='assigned_jobs'
    )
    reception_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='received_jobs'
    )
    advisor_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='advisor_jobs'
    )
    advisor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='advised_jobs'
    )
    
    # Audit
    checked_in_at = models.DateTimeField(null=True, blank=True)
    work_started_at = models.DateTimeField(null=True, blank=True)
    work_completed_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_jobs'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'operations_job_card'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['job_number']),
            models.Index(fields=['status']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.job_number} - {self.vehicle}"
    
    def save(self, *args, **kwargs):
        if not self.job_number:
            self.job_number = self._generate_job_number()
        super().save(*args, **kwargs)
    
    def _generate_job_number(self):
        """Generate unique job number: JC-YYYY-NNNNN"""
        year = timezone.now().year
        prefix = f"JC-{year}-"
        
        last_job = JobCard.objects.filter(
            job_number__startswith=prefix
        ).order_by('-job_number').first()
        
        if last_job:
            try:
                last_num = int(last_job.job_number.split('-')[-1])
                new_num = last_num + 1
            except (ValueError, IndexError):
                new_num = 1
        else:
            new_num = 1
        
        return f"{prefix}{new_num:05d}"
    
    def update_status(self, new_status, user=None, notes=''):
        """Update job status and log the change."""
        if new_status != self.status:
            old_status = self.status
            self.status = new_status
            
            # Update department based on status
            if new_status in ['pending', 'checked_in']:
                self.department = 'receipt'
            elif new_status in ['quality_check', 'ready', 'delivered']:
                self.department = 'qc'
            else:
                self.department = 'workshop'
            
            self.save()
            
            # Log status change
            JobStatusHistory.objects.create(
                job=self,
                from_status=old_status,
                to_status=new_status,
                changed_by=user,
                notes=notes
            )


class JobServiceLine(models.Model):
    """
    Individual service line items within a job card.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.ForeignKey(
        JobCard,
        on_delete=models.CASCADE,
        related_name='service_lines'
    )
    
    service_type = models.ForeignKey(
        ServiceType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Assignment
    assigned_technician = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_service_lines'
    )
    
    # Time
    estimated_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    actual_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Pricing
    labor_rate_type = models.CharField(
        max_length=10,
        choices=[('flat', 'Flat'), ('hourly', 'Hourly')],
        default='flat'
    )
    labor_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    labor_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Sequence
    sequence_order = models.PositiveIntegerField(default=0)
    
    # Timestamps
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'operations_job_service_line'
        ordering = ['sequence_order']
    
    def __str__(self):
        return f"{self.job.job_number} - {self.description[:50]}"
    
    def calculate_labor_total(self):
        """Calculate labor total based on rate type."""
        if self.labor_rate_type == 'flat':
            self.labor_total = self.labor_rate
        else:
            hours = self.actual_hours if self.actual_hours > 0 else self.estimated_hours
            self.labor_total = hours * self.labor_rate
        return self.labor_total


class JobStatusHistory(models.Model):
    """
    History of job status changes for audit trail.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.ForeignKey(
        JobCard,
        on_delete=models.CASCADE,
        related_name='status_history'
    )
    
    from_status = models.CharField(max_length=20)
    to_status = models.CharField(max_length=20)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True
    )
    reason = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    
    changed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'operations_job_status_history'
        ordering = ['-changed_at']
    
    def __str__(self):
        return f"{self.job.job_number}: {self.from_status} → {self.to_status}"


# =============================================================================
# INSPECTIONS
# =============================================================================

class InspectionTemplate(models.Model):
    """
    Templates for vehicle inspections.
    """
    TEMPLATE_TYPE_CHOICES = [
        ('quick_36', '36-Point Quick Check'),
        ('comprehensive_360', '360-Point Comprehensive'),
        ('custom', 'Custom'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    name_ar = models.CharField(max_length=200, blank=True)
    code = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)
    
    template_type = models.CharField(
        max_length=20,
        choices=TEMPLATE_TYPE_CHOICES,
        default='custom'
    )
    
    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'operations_inspection_template'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class InspectionCategory(models.Model):
    """
    Categories within an inspection template.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    template = models.ForeignKey(
        InspectionTemplate,
        on_delete=models.CASCADE,
        related_name='categories'
    )
    
    name = models.CharField(max_length=200)
    name_ar = models.CharField(max_length=200, blank=True)
    code = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True)
    
    sequence_order = models.PositiveIntegerField(default=0)
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'operations_inspection_category'
        ordering = ['sort_order']
    
    def __str__(self):
        return f"{self.template.name} - {self.name}"


class InspectionItem(models.Model):
    """
    Individual items to inspect within a category.
    """
    ITEM_TYPE_CHOICES = [
        ('check', 'Check (OK/Attention/Urgent)'),
        ('measure', 'Measurement'),
        ('photo', 'Photo Required'),
        ('text', 'Text Note'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.ForeignKey(
        InspectionCategory,
        on_delete=models.CASCADE,
        related_name='items'
    )
    
    name = models.CharField(max_length=200)
    name_ar = models.CharField(max_length=200, blank=True)
    code = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)
    
    item_type = models.CharField(
        max_length=10,
        choices=ITEM_TYPE_CHOICES,
        default='check'
    )
    
    is_required = models.BooleanField(default=True)
    sequence_order = models.PositiveIntegerField(default=0)
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    
    # For measurements
    unit = models.CharField(max_length=20, blank=True)  # e.g., "mm", "%"
    min_value = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    max_value = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    class Meta:
        db_table = 'operations_inspection_item'
        ordering = ['category__sequence_order', 'sort_order']
    
    def __str__(self):
        return f"{self.category.name} - {self.name}"


class Inspection(models.Model):
    """
    Actual inspection performed on a job.
    """
    INSPECTION_TYPE_CHOICES = [
        ('pre', 'Pre-Service Inspection'),
        ('post', 'Post-Service Inspection'),
        ('qc', 'Quality Control Inspection'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.ForeignKey(
        JobCard,
        on_delete=models.CASCADE,
        related_name='inspections'
    )
    template = models.ForeignKey(
        InspectionTemplate,
        on_delete=models.PROTECT,
        related_name='inspections'
    )
    
    inspection_type = models.CharField(
        max_length=10,
        choices=INSPECTION_TYPE_CHOICES,
        default='pre'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    inspector = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='performed_inspections'
    )
    
    notes = models.TextField(blank=True)
    findings_summary = models.TextField(blank=True)
    recommendations = models.TextField(blank=True)
    customer_informed = models.BooleanField(default=False)
    customer_informed_at = models.DateTimeField(null=True, blank=True)
    
    # Summary counts
    items_ok = models.PositiveIntegerField(default=0)
    items_attention = models.PositiveIntegerField(default=0)
    items_urgent = models.PositiveIntegerField(default=0)
    
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'operations_inspection'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.job.job_number} - {self.get_inspection_type_display()}"
    
    def update_summary(self):
        """Update summary counts from results."""
        results = self.results.all()
        self.items_ok = results.filter(result='ok').count()
        self.items_attention = results.filter(result='attention').count()
        self.items_urgent = results.filter(result='urgent').count()
        self.save(update_fields=['items_ok', 'items_attention', 'items_urgent'])


class InspectionResult(models.Model):
    """
    Result for each inspection item.
    """
    RESULT_CHOICES = [
        ('ok', 'OK'),
        ('attention', 'Needs Attention'),
        ('urgent', 'Urgent'),
        ('na', 'Not Applicable'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    inspection = models.ForeignKey(
        Inspection,
        on_delete=models.CASCADE,
        related_name='results'
    )
    item = models.ForeignKey(
        InspectionItem,
        on_delete=models.PROTECT
    )
    
    result = models.CharField(max_length=10, choices=RESULT_CHOICES, default='ok')
    status = models.CharField(max_length=10, choices=RESULT_CHOICES, default='ok')
    notes = models.TextField(blank=True)
    requires_attention = models.BooleanField(default=False)
    estimated_repair_cost = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    priority = models.CharField(max_length=10, choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('urgent', 'Urgent')], default='medium')
    added_to_quote = models.BooleanField(default=False)
    marked_at = models.DateTimeField(null=True, blank=True)
    
    # For measurements
    measured_value = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    
    # Link to quote if this finding generated a quote item
    generated_quote_item = models.ForeignKey(
        'QuoteItem',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='source_inspection_results'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'operations_inspection_result'
        unique_together = ['inspection', 'item']
    
    def __str__(self):
        return f"{self.item.name}: {self.get_result_display()}"


class InspectionPhoto(models.Model):
    """
    Photos taken during inspection.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    inspection = models.ForeignKey(
        Inspection,
        on_delete=models.CASCADE,
        related_name='photos'
    )
    result = models.ForeignKey(
        InspectionResult,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    item = models.ForeignKey(
        InspectionItem,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    
    photo_url = models.URLField()
    thumbnail_url = models.URLField(blank=True)
    description = models.CharField(max_length=500, blank=True)
    
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'operations_inspection_photo'
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"Photo for {self.inspection}"


# =============================================================================
# QUOTES
# =============================================================================

class Quote(models.Model):
    """
    Quotation for job work.
    """
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('sent', 'Sent to Customer'),
        ('viewed', 'Viewed'),
        ('approved', 'Approved'),
        ('partially_approved', 'Partially Approved'),
        ('rejected', 'Rejected'),
        ('expired', 'Expired'),
        ('revised', 'Revised'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    quote_number = models.CharField(max_length=20, unique=True, editable=False)
    
    job = models.ForeignKey(
        JobCard,
        on_delete=models.CASCADE,
        related_name='quotes'
    )
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Supplementary Quote
    is_supplementary = models.BooleanField(default=False)
    supplementary_reason = models.TextField(blank=True)
    parent_quote = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='revisions'
    )
    revision_number = models.PositiveIntegerField(default=0)
    
    # Totals
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=5)  # VAT %
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount_type = models.CharField(
        max_length=10,
        choices=[('percentage', 'Percentage'), ('fixed', 'Fixed Amount')],
        default='percentage'
    )
    discount_value = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Validity
    valid_until = models.DateTimeField(null=True, blank=True)
    
    # Customer Approval
    approval_token = models.UUIDField(default=uuid.uuid4, editable=False)
    approval_token_expires = models.DateTimeField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    viewed_at = models.DateTimeField(null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    rejected_at = models.DateTimeField(null=True, blank=True)
    approved_by_customer = models.BooleanField(default=False)  # True if customer approved
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_quotes'
    )
    rejection_reason = models.TextField(blank=True)
    
    # Notes
    customer_notes = models.TextField(blank=True)
    internal_notes = models.TextField(blank=True)
    terms_and_conditions = models.TextField(blank=True)
    
    # Audit
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_quotes'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'operations_quote'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['quote_number']),
            models.Index(fields=['approval_token']),
        ]
    
    def __str__(self):
        return f"{self.quote_number} - {self.job.job_number}"
    
    def save(self, *args, **kwargs):
        if not self.quote_number:
            self.quote_number = self._generate_quote_number()
        super().save(*args, **kwargs)
    
    def _generate_quote_number(self):
        """Generate unique quote number: QT-YYYY-NNNNN"""
        year = timezone.now().year
        prefix = f"QT-{year}-"
        
        last_quote = Quote.objects.filter(
            quote_number__startswith=prefix
        ).order_by('-quote_number').first()
        
        if last_quote:
            try:
                last_num = int(last_quote.quote_number.split('-')[-1])
                new_num = last_num + 1
            except (ValueError, IndexError):
                new_num = 1
        else:
            new_num = 1
        
        return f"{prefix}{new_num:05d}"
    
    def calculate_totals(self):
        """Calculate quote totals from items."""
        items = self.items.filter(is_approved=True) if self.status == 'partially_approved' else self.items.all()
        
        self.subtotal = sum(item.total for item in items)
        
        # Calculate discount
        if self.discount_type == 'percentage':
            self.discount_amount = self.subtotal * (self.discount_value / 100)
        else:
            self.discount_amount = self.discount_value
        
        # Calculate tax
        taxable = self.subtotal - self.discount_amount
        self.tax_amount = taxable * (self.tax_rate / 100)
        
        # Final total
        self.total = taxable + self.tax_amount
        
        return self.total


class QuoteItem(models.Model):
    """
    Individual items in a quote.
    """
    ITEM_TYPE_CHOICES = [
        ('labor', 'Labor'),
        ('part', 'Part'),
        ('sublet', 'Sublet/Outsourced'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    quote = models.ForeignKey(
        Quote,
        on_delete=models.CASCADE,
        related_name='items'
    )
    
    item_type = models.CharField(max_length=10, choices=ITEM_TYPE_CHOICES, default='labor')
    
    # Link to service line if labor
    service_line = models.ForeignKey(
        JobServiceLine,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='quote_items'
    )
    
    # Link to part if part (will be from inventory in Phase 3)
    part_id = models.UUIDField(null=True, blank=True)
    part_name = models.CharField(max_length=200, blank=True)
    part_number = models.CharField(max_length=100, blank=True)
    unit = models.CharField(max_length=50, blank=True)
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    description = models.TextField()
    
    # Pricing
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=1)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Cost for margin tracking
    cost_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Approval
    is_approved = models.BooleanField(default=True)  # For partial approval
    
    # Origin
    is_from_inspection = models.BooleanField(default=False)
    inspection_result = models.ForeignKey(
        'InspectionResult',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='quote_items'
    )
    
    # Notes
    technician_notes = models.TextField(blank=True)
    
    # Order
    sequence_order = models.PositiveIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'operations_quote_item'
        ordering = ['sequence_order']
    
    def __str__(self):
        return f"{self.quote.quote_number} - {self.description[:50]}"
    
    def save(self, *args, **kwargs):
        self.total = self.quantity * self.unit_price
        super().save(*args, **kwargs)

    def get_line_total(self):
        """Calculate line total after discount."""
        total = self.quantity * self.unit_price
        if self.discount_percent:
            self.discount_amount = total * (self.discount_percent / 100)
        return total - (self.discount_amount or 0)
    
    @property
    def margin(self):
        """Calculate margin on this item."""
        if self.cost_price > 0:
            return ((self.unit_price - self.cost_price) / self.cost_price) * 100
        return 0


class QuoteApprovalLog(models.Model):
    """
    Log of quote approval actions.
    """
    ACTION_CHOICES = [
        ('sent', 'Sent to Customer'),
        ('viewed', 'Viewed by Customer'),
        ('approved', 'Approved'),
        ('partially_approved', 'Partially Approved'),
        ('rejected', 'Rejected'),
        ('expired', 'Expired'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    quote = models.ForeignKey(
        Quote,
        on_delete=models.CASCADE,
        related_name='approval_logs'
    )
    
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    items_approved = models.JSONField(default=list)  # List of approved item IDs
    items_rejected = models.JSONField(default=list)
    
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    
    notes = models.TextField(blank=True)
    action_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='quote_actions'
    )
    action_at = models.DateTimeField(null=True, blank=True)
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'operations_quote_approval_log'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.quote.quote_number} - {self.action}"


# =============================================================================
# JOB ASSIGNMENTS & TIME TRACKING
# =============================================================================

class JobAssignment(models.Model):
    """
    Assignment of technicians to jobs.
    """
    STATUS_CHOICES = [
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('paused', 'Paused'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.ForeignKey(
        JobCard,
        on_delete=models.CASCADE,
        related_name='technician_assignments'
    )
    technician = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='job_assignments'
    )
    service_line = models.ForeignKey(
        JobServiceLine,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assignments'
    )
    
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_assignments'
    )
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='assigned')
    
    # Time
    estimated_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    actual_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Scheduled
    scheduled_start = models.DateTimeField(null=True, blank=True)
    scheduled_end = models.DateTimeField(null=True, blank=True)
    
    # Actual times
    assigned_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'operations_job_assignment'
        ordering = ['-assigned_at']
    
    def __str__(self):
        return f"{self.job.job_number} - {self.technician.full_name}"


class BayAssignment(models.Model):
    """
    Assignment of jobs to bays.
    """
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.ForeignKey(
        JobCard,
        on_delete=models.CASCADE,
        related_name='bay_assignments'
    )
    bay = models.ForeignKey(
        Bay,
        on_delete=models.CASCADE,
        related_name='bay_assignments'
    )
    
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True
    )
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    
    # Scheduled vs Actual
    scheduled_start = models.DateTimeField(null=True, blank=True)
    scheduled_end = models.DateTimeField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'operations_bay_assignment'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.job.job_number} in {self.bay.name}"
    
    @property
    def duration_minutes(self):
        """Calculate actual bay occupation time."""
        if self.started_at and self.ended_at:
            delta = self.ended_at - self.started_at
            return int(delta.total_seconds() / 60)
        return 0


class TimeEntry(models.Model):
    """
    Time entries for technician work tracking.
    """
    ENTRY_TYPE_CHOICES = [
        ('work', 'Work'),
        ('wait_parts', 'Waiting for Parts'),
        ('wait_approval', 'Waiting for Approval'),
        ('break', 'Break'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.ForeignKey(
        JobCard,
        on_delete=models.CASCADE,
        related_name='time_entries'
    )
    technician = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='time_entries'
    )
    assignment = models.ForeignKey(
        JobAssignment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='time_entries'
    )
    
    entry_type = models.CharField(
        max_length=20,
        choices=ENTRY_TYPE_CHOICES,
        default='work'
    )
    
    clock_in = models.DateTimeField()
    clock_out = models.DateTimeField(null=True, blank=True)
    duration_minutes = models.PositiveIntegerField(default=0)
    
    is_billable = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'operations_time_entry'
        ordering = ['-clock_in']
    
    def __str__(self):
        return f"{self.technician.full_name} - {self.job.job_number}"
    
    def save(self, *args, **kwargs):
        if self.clock_in and self.clock_out:
            delta = self.clock_out - self.clock_in
            self.duration_minutes = int(delta.total_seconds() / 60)
        super().save(*args, **kwargs)


# =============================================================================
# QUALITY CONTROL
# =============================================================================

class QCTemplate(models.Model):
    """
    Template for quality control checklists.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    name_ar = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    
    includes_road_test = models.BooleanField(default=False)
    
    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'operations_qc_template'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class QCItem(models.Model):
    """
    Individual QC check items.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    template = models.ForeignKey(
        QCTemplate,
        on_delete=models.CASCADE,
        related_name='items'
    )
    
    category = models.CharField(max_length=100)
    name = models.CharField(max_length=200)
    name_ar = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    is_critical = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    
    sequence_order = models.PositiveIntegerField(default=0)
    
    class Meta:
        db_table = 'operations_qc_item'
        ordering = ['sort_order']
    
    def __str__(self):
        return f"{self.category} - {self.name}"


class QCCheck(models.Model):
    """
    Quality control check for a job.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('passed', 'Passed'),
        ('failed', 'Failed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.ForeignKey(
        JobCard,
        on_delete=models.CASCADE,
        related_name='qc_checks'
    )
    template = models.ForeignKey(
        QCTemplate,
        on_delete=models.PROTECT,
        related_name='checks'
    )
    
    inspector = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='qc_inspections'
    )
    
    round_number = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Road test
    road_test_required = models.BooleanField(default=False)
    road_test_completed = models.BooleanField(default=False)
    road_test_done = models.BooleanField(default=False)
    road_test_mileage = models.PositiveIntegerField(null=True, blank=True)
    road_test_notes = models.TextField(blank=True)
    overall_notes = models.TextField(blank=True)
    
    # Failure
    failure_reason = models.TextField(blank=True)
    
    # Times
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'operations_qc_check'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"QC for {self.job.job_number} (Round {self.round_number})"


class QCItemResult(models.Model):
    """
    Result for each QC item.
    """
    RESULT_CHOICES = [
        ('pass', 'Pass'),
        ('fail', 'Fail'),
        ('na', 'Not Applicable'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    qc_check = models.ForeignKey(
        QCCheck,
        on_delete=models.CASCADE,
        related_name='item_results'
    )
    item = models.ForeignKey(
        QCItem,
        on_delete=models.PROTECT
    )
    
    result = models.CharField(max_length=10, choices=RESULT_CHOICES, default='pass')
    status = models.CharField(
        max_length=10,
        choices=[('pending', 'Pending'), ('pass', 'Pass'), ('fail', 'Fail'), ('na', 'Not Applicable')],
        default='pending'
    )
    notes = models.TextField(blank=True)
    photo_url = models.URLField(blank=True)
    checked_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'operations_qc_item_result'
        unique_together = ['qc_check', 'item']
    
    def __str__(self):
        return f"{self.item.name}: {self.result}"


class DeliveryChecklist(models.Model):
    """
    Final delivery checklist before customer pickup.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.OneToOneField(
        JobCard,
        on_delete=models.CASCADE,
        related_name='delivery_checklist'
    )
    
    # Checklist items
    car_washed = models.BooleanField(default=False)
    interior_cleaned = models.BooleanField(default=False)
    keys_returned = models.BooleanField(default=False)
    documents_ready = models.BooleanField(default=False)
    customer_belongings_checked = models.BooleanField(default=False)
    tools_removed = models.BooleanField(default=False)
    protective_covers_removed = models.BooleanField(default=False)
    vehicle_washed = models.BooleanField(default=False)
    documents_returned = models.BooleanField(default=False)
    valuables_returned = models.BooleanField(default=False)
    customer_walkthrough = models.BooleanField(default=False)
    photos_taken = models.BooleanField(default=False)
    completion_notes = models.TextField(blank=True)
    
    # Final state
    final_mileage = models.PositiveIntegerField(null=True, blank=True)
    final_fuel_level = models.CharField(max_length=20, blank=True)
    
    # Photos
    final_photos = models.JSONField(default=list)
    
    # Customer sign-off
    customer_signature = models.TextField(blank=True)
    customer_satisfied = models.BooleanField(default=True)
    customer_feedback = models.TextField(blank=True)
    
    completed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True
    )
    completed_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'operations_delivery_checklist'
    
    def __str__(self):
        return f"Delivery checklist for {self.job.job_number}"
    
    @property
    def is_complete(self):
        """Check if all required items are checked."""
        return all([
            self.car_washed,
            self.interior_cleaned,
            self.keys_returned,
            self.documents_ready,
            self.customer_belongings_checked,
        ])


# =============================================================================
# APPOINTMENTS
# =============================================================================

class TimeSlot(models.Model):
    """
    Available time slots for appointments.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    day_of_week = models.PositiveSmallIntegerField(
        choices=[(i, d) for i, d in enumerate(['Sunday', 'Monday', 'Tuesday', 
                                               'Wednesday', 'Thursday', 'Friday', 'Saturday'])]
    )
    start_time = models.TimeField()
    end_time = models.TimeField()
    slot_duration_minutes = models.PositiveIntegerField(default=0)
    
    max_appointments = models.PositiveIntegerField(default=1)
    
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'operations_time_slot'
        ordering = ['day_of_week', 'start_time']
        unique_together = ['day_of_week', 'start_time', 'end_time']
    
    def __str__(self):
        day = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'][self.day_of_week]
        return f"{day} {self.start_time.strftime('%H:%M')} - {self.end_time.strftime('%H:%M')}"

    def save(self, *args, **kwargs):
        if self.start_time and self.end_time:
            delta = datetime.combine(timezone.now().date(), self.end_time) - datetime.combine(timezone.now().date(), self.start_time)
            self.slot_duration_minutes = max(int(delta.total_seconds() / 60), 0)
        super().save(*args, **kwargs)


class Appointment(models.Model):
    """
    Customer appointments.
    """
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('confirmed', 'Confirmed'),
        ('arrived', 'Arrived'),
        ('no_show', 'No Show'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    customer = models.ForeignKey(
        'customers.Customer',
        on_delete=models.CASCADE,
        related_name='appointments'
    )
    vehicle = models.ForeignKey(
        'vehicles.Vehicle',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='appointments'
    )
    
    service_category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    service_type = models.ForeignKey(
        ServiceType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    description = models.TextField(blank=True)
    
    # Scheduling
    appointment_date = models.DateField()
    appointment_time = models.TimeField(null=True, blank=True)
    time_slot = models.ForeignKey(
        TimeSlot,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    preferred_time = models.TimeField(null=True, blank=True)
    
    # Estimates
    estimated_duration_hours = models.DecimalField(
        max_digits=4, decimal_places=2, default=1
    )
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    
    # Customer notes
    notes = models.TextField(blank=True)
    customer_notes = models.TextField(blank=True)
    internal_notes = models.TextField(blank=True)
    
    # Reminders
    reminder_sent = models.BooleanField(default=False)
    reminder_sent_at = models.DateTimeField(null=True, blank=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    
    # Linked job (created when customer arrives)
    job = models.OneToOneField(
        JobCard,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='appointment'
    )
    
    # Audit
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_appointments'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'operations_appointment'
        ordering = ['appointment_date', 'appointment_time']
    
    def __str__(self):
        return f"Appointment: {self.customer.display_name} on {self.appointment_date}"


class QuickCSSurvey(models.Model):
    """
    Quick Customer Satisfaction survey after job completion.
    Captures 5-question satisfaction survey (1-5 scale).
    """
    SUBMITTED_VIA_CHOICES = [
        ('whatsapp', 'WhatsApp'),
        ('sms', 'SMS'),
        ('portal', 'Customer Portal'),
        ('in_person', 'In Person'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.OneToOneField(
        JobCard,
        on_delete=models.CASCADE,
        related_name='cs_survey'
    )
    
    # Survey Questions (1-5 scale)
    q1_advisor_satisfaction = models.PositiveIntegerField(
        default=5,
        help_text='How satisfied are you with your service advisor? (1-5)'
    )
    q2_requests_completed = models.PositiveIntegerField(
        default=5,
        help_text='Were all your requests completed? (1-5)'
    )
    q3_wait_time_acceptable = models.PositiveIntegerField(
        default=5,
        help_text='Was the wait time acceptable? (1-5)'
    )
    q4_promise_time_met = models.PositiveIntegerField(
        default=5,
        help_text='Was the promised time met? (1-5)'
    )
    q5_explanation_clear = models.PositiveIntegerField(
        default=5,
        help_text='Was the explanation of work clear? (1-5)'
    )
    
    # Overall feedback
    customer_comment = models.TextField(blank=True)
    
    # Meta info
    submitted_via = models.CharField(
        max_length=20,
        choices=SUBMITTED_VIA_CHOICES,
        default='portal'
    )
    submitted_at = models.DateTimeField(auto_now_add=True)
    
    # Audit
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'operations_quick_cs_survey'
        verbose_name = 'CS Survey'
        verbose_name_plural = 'CS Surveys'
        ordering = ['-submitted_at']
    
    def __str__(self):
        return f"Survey - {self.job.job_number}: Score {self.overall_score()}/5"
    
    def overall_score(self):
        """Calculate average satisfaction score."""
        total = (
            self.q1_advisor_satisfaction +
            self.q2_requests_completed +
            self.q3_wait_time_acceptable +
            self.q4_promise_time_met +
            self.q5_explanation_clear
        )
        return round(total / 5, 2)
    
    def is_satisfied(self):
        """Check if customer is satisfied (score >= 4.0)."""
        return self.overall_score() >= 4.0


# =============================================================================
# PRODUCTION GROUPS & OBJECTIVES (Large/Enterprise Tiers)
# =============================================================================

class ProductionGroup(models.Model):
    """
    Production groups for Large/Enterprise tier workshops.
    Supports lateral groups, simple groups, team groups, and super groups.
    """
    GROUP_TYPE_CHOICES = [
        ('lateral', 'Lateral Support Group'),
        ('simple', 'Simple Support Group'),
        ('team', 'Production Team'),
        ('super_simple', 'Super Group - Simple'),
        ('super_lateral', 'Super Group - Lateral'),
        ('super_team', 'Super Group - Team'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, blank=True)
    description = models.TextField(blank=True)
    
    group_type = models.CharField(
        max_length=20,
        choices=GROUP_TYPE_CHOICES,
        default='lateral'
    )
    
    # Leadership
    group_leader = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='led_groups',
        help_text='Productive technician who also dispatches (max 5 techs)'
    )
    lead_technician = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='lead_tech_groups',
        help_text='Backup for group leader'
    )
    production_unit_leader = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='pul_groups',
        help_text='For Super Groups - handles dispatch and QC'
    )
    
    # For Super Groups
    senior_advisor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='senior_advisor_groups',
        help_text='Sales leadership, customer escalations'
    )
    junior_advisor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='junior_advisor_groups',
        help_text='Day-to-day customer handling'
    )
    
    # Physical Assignment
    assigned_bays = models.ManyToManyField(
        Bay,
        blank=True,
        related_name='production_groups'
    )
    
    # Settings
    max_technicians = models.PositiveIntegerField(default=5)
    is_active = models.BooleanField(default=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'operations_production_group'
        ordering = ['name']
        verbose_name = 'Production Group'
        verbose_name_plural = 'Production Groups'
    
    def __str__(self):
        return f"{self.name} ({self.get_group_type_display()})"
    
    def get_member_count(self):
        """Get current number of active members."""
        return self.memberships.filter(is_active=True).count()
    
    def can_add_member(self):
        """Check if group can accept more members."""
        return self.get_member_count() < self.max_technicians


class GroupMembership(models.Model):
    """
    Technician membership in a production group.
    """
    ROLE_CHOICES = [
        ('leader', 'Group Leader'),
        ('lead_tech', 'Lead Technician'),
        ('technician', 'Technician'),
        ('apprentice', 'Apprentice'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    group = models.ForeignKey(
        ProductionGroup,
        on_delete=models.CASCADE,
        related_name='memberships'
    )
    technician = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='group_memberships'
    )
    
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='technician'
    )
    
    # Pay rates
    pay_rate = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text='Hourly or per-FRH pay rate'
    )
    override_rate = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Group leader override rate per FRH flagged by group'
    )
    
    # Membership dates
    joined_at = models.DateTimeField(auto_now_add=True)
    left_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'operations_group_membership'
        ordering = ['-joined_at']
        unique_together = ['group', 'technician', 'is_active']
    
    def __str__(self):
        return f"{self.technician.get_full_name()} - {self.group.name} ({self.get_role_display()})"


class ProductionObjective(models.Model):
    """
    Daily/Weekly/Monthly production targets per technician.
    Used for performance tracking and 3-day call-in alerts.
    """
    PERIOD_TYPE_CHOICES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    technician = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='production_objectives'
    )
    group = models.ForeignKey(
        ProductionGroup,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='objectives'
    )
    
    period_type = models.CharField(
        max_length=10,
        choices=PERIOD_TYPE_CHOICES,
        default='daily'
    )
    period_date = models.DateField()
    
    # Targets
    target_frh = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        help_text='Target Flat Rate Hours'
    )
    target_units = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text='Target number of jobs completed'
    )
    target_revenue = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Target revenue amount'
    )
    
    # Actuals (updated throughout day)
    actual_frh = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=0
    )
    actual_units = models.PositiveIntegerField(default=0)
    actual_revenue = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    
    # Calculations
    productivity_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='(actual_frh / target_frh) * 100'
    )
    is_met = models.BooleanField(default=False)
    
    # 3-Day Call-in Tracking
    consecutive_misses = models.PositiveIntegerField(
        default=0,
        help_text='Consecutive days below objective'
    )
    call_in_triggered = models.BooleanField(default=False)
    call_in_date = models.DateField(null=True, blank=True)
    call_in_notes = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'operations_production_objective'
        ordering = ['-period_date']
        unique_together = ['technician', 'period_type', 'period_date']
        verbose_name = 'Production Objective'
        verbose_name_plural = 'Production Objectives'
    
    def __str__(self):
        return f"{self.technician.get_full_name()} - {self.period_date} ({self.productivity_percentage}%)"
    
    def calculate_productivity(self):
        """Calculate productivity percentage."""
        if self.target_frh > 0:
            self.productivity_percentage = round(
                (self.actual_frh / self.target_frh) * 100,
                2
            )
            self.is_met = self.productivity_percentage >= 100
        else:
            self.productivity_percentage = 0
            self.is_met = False
        return self.productivity_percentage
    
    def update_actuals(self, frh=None, units=None, revenue=None):
        """Update actual values and recalculate productivity."""
        if frh is not None:
            self.actual_frh += frh
        if units is not None:
            self.actual_units += units
        if revenue is not None:
            self.actual_revenue += revenue
        
        self.calculate_productivity()
        self.save()

