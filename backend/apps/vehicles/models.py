"""
Vehicles Models - Phase 2

Vehicle management with damage tracking and service history.
Stored in tenant databases.
"""
import uuid
from django.db import models
from django.conf import settings


class Vehicle(models.Model):
    """
    Vehicle model for customer vehicles.
    Tracks vehicle details, damage markers, and service history.
    """
    ENGINE_TYPE_CHOICES = [
        ('gasoline', 'Gasoline'),
        ('diesel', 'Diesel'),
        ('hybrid', 'Hybrid'),
        ('electric', 'Electric'),
        ('lpg', 'LPG'),
        ('other', 'Other'),
    ]
    
    TRANSMISSION_CHOICES = [
        ('automatic', 'Automatic'),
        ('manual', 'Manual'),
        ('cvt', 'CVT'),
        ('semi_auto', 'Semi-Automatic'),
        ('other', 'Other'),
    ]
    
    FUEL_TYPE_CHOICES = [
        ('petrol', 'Petrol'),
        ('diesel', 'Diesel'),
        ('electric', 'Electric'),
        ('hybrid', 'Hybrid'),
        ('lpg', 'LPG'),
        ('cng', 'CNG'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Owner
    customer = models.ForeignKey(
        'customers.Customer',
        on_delete=models.CASCADE,
        related_name='vehicles'
    )
    
    # Vehicle Identification
    license_plate = models.CharField(max_length=20)
    vin = models.CharField(max_length=17, blank=True, verbose_name='VIN')
    
    # Basic Info
    make = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    year = models.PositiveIntegerField()
    color = models.CharField(max_length=50, blank=True)
    
    # Technical Details
    engine_type = models.CharField(
        max_length=20,
        choices=ENGINE_TYPE_CHOICES,
        blank=True
    )
    engine_size = models.CharField(max_length=20, blank=True)  # e.g., "2.0L", "3000cc"
    transmission = models.CharField(
        max_length=20,
        choices=TRANSMISSION_CHOICES,
        blank=True
    )
    fuel_type = models.CharField(
        max_length=20,
        choices=FUEL_TYPE_CHOICES,
        blank=True
    )
    drive_type = models.CharField(
        max_length=10,
        choices=[
            ('fwd', 'Front-Wheel Drive'),
            ('rwd', 'Rear-Wheel Drive'),
            ('awd', 'All-Wheel Drive'),
            ('4wd', '4-Wheel Drive'),
        ],
        blank=True
    )
    
    # Additional Vehicle Info
    body_type = models.CharField(
        max_length=20,
        choices=[
            ('sedan', 'Sedan'),
            ('suv', 'SUV'),
            ('hatchback', 'Hatchback'),
            ('coupe', 'Coupe'),
            ('convertible', 'Convertible'),
            ('wagon', 'Wagon'),
            ('pickup', 'Pickup'),
            ('van', 'Van'),
            ('truck', 'Truck'),
            ('motorcycle', 'Motorcycle'),
            ('other', 'Other'),
        ],
        blank=True
    )
    doors = models.PositiveSmallIntegerField(null=True, blank=True)
    seats = models.PositiveSmallIntegerField(null=True, blank=True)
    
    # Mileage Tracking
    current_mileage = models.PositiveIntegerField(default=0)
    mileage_unit = models.CharField(
        max_length=5,
        choices=[('km', 'Kilometers'), ('mi', 'Miles')],
        default='km'
    )
    last_service_date = models.DateField(null=True, blank=True)
    last_service_mileage = models.PositiveIntegerField(null=True, blank=True)
    
    # Insurance
    insurance_company = models.CharField(max_length=200, blank=True)
    insurance_policy_number = models.CharField(max_length=100, blank=True)
    insurance_expiry = models.DateField(null=True, blank=True)
    
    # Registration
    registration_expiry = models.DateField(null=True, blank=True)
    registration_emirate = models.CharField(max_length=50, blank=True)  # For UAE
    
    # VIN Decoded Data (from NHTSA/CarMD)
    vin_decoded_data = models.JSONField(null=True, blank=True)
    vin_decoded_at = models.DateTimeField(null=True, blank=True)
    
    # Notes
    notes = models.TextField(blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Audit
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_vehicles'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'vehicles_vehicle'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['license_plate']),
            models.Index(fields=['vin']),
            models.Index(fields=['make', 'model']),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['license_plate'],
                name='unique_license_plate'
            )
        ]
    
    def __str__(self):
        return f"{self.year} {self.make} {self.model} ({self.license_plate})"
    
    @property
    def display_name(self):
        """Human-readable vehicle name."""
        return f"{self.year} {self.make} {self.model}"
    
    @property
    def full_description(self):
        """Full vehicle description."""
        parts = [str(self.year), self.make, self.model]
        if self.color:
            parts.append(f"({self.color})")
        return " ".join(parts)
    
    def update_mileage(self, new_mileage):
        """Update mileage if new value is higher."""
        if new_mileage > self.current_mileage:
            self.current_mileage = new_mileage
            self.save(update_fields=['current_mileage', 'updated_at'])
    
    def get_service_history(self):
        """Get all completed jobs for this vehicle."""
        from apps.operations.models import JobCard
        return JobCard.objects.filter(
            vehicle=self,
            status='delivered'
        ).order_by('-delivered_at')
    
    def get_active_jobs(self):
        """Get all active jobs for this vehicle."""
        from apps.operations.models import JobCard
        return JobCard.objects.filter(
            vehicle=self
        ).exclude(
            status__in=['delivered', 'cancelled']
        )


class VehiclePhoto(models.Model):
    """
    Photos of the vehicle (general, damage, documents).
    """
    PHOTO_TYPE_CHOICES = [
        ('general', 'General'),
        ('damage', 'Damage'),
        ('before', 'Before Service'),
        ('after', 'After Service'),
        ('document', 'Document'),
        ('inspection', 'Inspection'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.CASCADE,
        related_name='photos'
    )
    
    photo_type = models.CharField(
        max_length=20,
        choices=PHOTO_TYPE_CHOICES,
        default='general'
    )
    photo_url = models.URLField()
    thumbnail_url = models.URLField(blank=True)
    
    description = models.CharField(max_length=500, blank=True)
    
    # Link to job if applicable
    job = models.ForeignKey(
        'operations.JobCard',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='vehicle_photos'
    )
    
    # Audit
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'vehicles_vehicle_photo'
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.photo_type} photo for {self.vehicle}"


class DamageMarker(models.Model):
    """
    Damage markers on the 5-view vehicle SVG diagram.
    Each marker represents a point of damage with photos.
    """
    VIEW_CHOICES = [
        ('front', 'Front View'),
        ('back', 'Back View'),
        ('left', 'Left Side'),
        ('right', 'Right Side'),
        ('top', 'Top View'),
    ]
    
    SEVERITY_CHOICES = [
        ('minor', 'Minor'),
        ('moderate', 'Moderate'),
        ('severe', 'Severe'),
    ]
    
    DAMAGE_TYPE_CHOICES = [
        ('scratch', 'Scratch'),
        ('dent', 'Dent'),
        ('crack', 'Crack'),
        ('rust', 'Rust'),
        ('paint', 'Paint Damage'),
        ('broken', 'Broken Part'),
        ('missing', 'Missing Part'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.CASCADE,
        related_name='damage_markers'
    )
    
    # Position on SVG (percentage 0-100)
    view = models.CharField(max_length=10, choices=VIEW_CHOICES)
    x_position = models.DecimalField(max_digits=5, decimal_places=2)  # 0.00 - 100.00
    y_position = models.DecimalField(max_digits=5, decimal_places=2)  # 0.00 - 100.00
    
    # Damage Details
    damage_type = models.CharField(
        max_length=20,
        choices=DAMAGE_TYPE_CHOICES,
        default='other'
    )
    severity = models.CharField(
        max_length=10,
        choices=SEVERITY_CHOICES,
        default='minor'
    )
    description = models.TextField(blank=True)
    
    # Photos for this specific damage point
    photos = models.JSONField(default=list)  # List of photo URLs
    
    # Link to job (if marked during a specific visit)
    job = models.ForeignKey(
        'operations.JobCard',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='damage_markers'
    )
    
    # Status
    is_repaired = models.BooleanField(default=False)
    repaired_job = models.ForeignKey(
        'operations.JobCard',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='repaired_damages'
    )
    repaired_at = models.DateTimeField(null=True, blank=True)
    
    # Pre-existing damage (not workshop's responsibility)
    is_pre_existing = models.BooleanField(default=True)
    acknowledged_by_customer = models.BooleanField(default=False)
    
    # Audit
    marked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='marked_damages'
    )
    marked_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'vehicles_damage_marker'
        ordering = ['-marked_at']
    
    def __str__(self):
        return f"{self.damage_type} on {self.vehicle} ({self.view})"
    
    @property
    def severity_color(self):
        """Return color code for severity level."""
        colors = {
            'minor': '#FCD34D',     # Yellow
            'moderate': '#FB923C',  # Orange
            'severe': '#EF4444',    # Red
        }
        return colors.get(self.severity, '#6B7280')


class VehicleDocument(models.Model):
    """
    Documents related to a vehicle (registration, insurance, etc.).
    """
    DOCUMENT_TYPE_CHOICES = [
        ('registration', 'Registration'),
        ('insurance', 'Insurance'),
        ('service_book', 'Service Book'),
        ('warranty', 'Warranty'),
        ('ownership', 'Ownership'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vehicle = models.ForeignKey(
        Vehicle,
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
    file_size = models.PositiveIntegerField(default=0)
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
        db_table = 'vehicles_vehicle_document'
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.name} for {self.vehicle}"
