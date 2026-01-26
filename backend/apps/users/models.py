"""
Users Models

Custom user model and role-based access control.
Stored in tenant databases.
"""
import uuid
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.utils import timezone as django_tz


class UserManager(BaseUserManager):
    """Custom user manager using email instead of username."""
    
    def create_user(self, email, password=None, **extra_fields):
        """Create and save a regular user."""
        if not email:
            raise ValueError('Email is required')
        
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        """Create and save a superuser."""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('role', 'owner')
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom User model using email as username.
    Includes role-based access control.
    """
    
    ROLE_CHOICES = [
        ('owner', 'Workshop Owner'),
        ('manager', 'Workshop Manager'),
        ('advisor', 'Service Advisor'),
        ('engineer', 'Workshop Engineer'),
        ('technician', 'Technician'),
        ('accountant', 'Accountant'),
        ('hr', 'HR'),
        ('qc', 'Quality Control'),
        ('customer', 'Customer'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    
    # Personal Information
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.URLField(blank=True)
    
    # Role
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='technician')
    
    # Status
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    
    # Settings
    language = models.CharField(max_length=5, default='en')
    timezone = models.CharField(max_length=50, default='Asia/Dubai')
    
    # Notifications
    email_notifications = models.BooleanField(default=True)
    push_notifications = models.BooleanField(default=True)
    whatsapp_notifications = models.BooleanField(default=False)
    
    # Timestamps
    date_joined = models.DateTimeField(default=django_tz.now)
    last_login = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Google OAuth
    google_id = models.CharField(max_length=100, blank=True, null=True)
    
    objects = UserManager()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']
    
    class Meta:
        db_table = 'users_user'
        ordering = ['-date_joined']
    
    def __str__(self):
        return self.email
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()
    
    def has_role(self, role):
        """Check if user has a specific role."""
        return self.role == role
    
    def has_any_role(self, roles):
        """Check if user has any of the specified roles."""
        return self.role in roles
    
    def is_workshop_staff(self):
        """Check if user is workshop staff (not a customer)."""
        return self.role != 'customer'


class Role(models.Model):
    """
    Custom roles for fine-grained permissions.
    Beyond the basic role choices.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    
    # Parent role for inheritance
    base_role = models.CharField(max_length=20, choices=User.ROLE_CHOICES)
    
    # Permissions (stored as JSON)
    permissions = models.JSONField(default=dict)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'users_role'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Permission(models.Model):
    """
    Permission definitions for the system.
    Used for fine-grained access control.
    """
    MODULES = [
        ('customers', 'Customers'),
        ('vehicles', 'Vehicles'),
        ('operations', 'Operations'),
        ('inventory', 'Inventory'),
        ('finance', 'Finance'),
        ('hr', 'HR'),
        ('reports', 'Reports'),
        ('settings', 'Settings'),
    ]
    
    ACTIONS = [
        ('create', 'Create'),
        ('read', 'Read'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('approve', 'Approve'),
        ('export', 'Export'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    module = models.CharField(max_length=50, choices=MODULES)
    action = models.CharField(max_length=20, choices=ACTIONS)
    
    class Meta:
        db_table = 'users_permission'
        ordering = ['module', 'action']
    
    def __str__(self):
        return f"{self.module}.{self.action}"


class UserActivity(models.Model):
    """
    Track user activity for audit purposes.
    """
    ACTION_TYPES = [
        ('login', 'Login'),
        ('logout', 'Logout'),
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('view', 'View'),
        ('export', 'Export'),
        ('approve', 'Approve'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    
    action = models.CharField(max_length=20, choices=ACTION_TYPES)
    module = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    
    # Target object
    target_type = models.CharField(max_length=100, blank=True)
    target_id = models.CharField(max_length=100, blank=True)
    
    # Request info
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    
    # Timestamp
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'users_activity'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.email} - {self.action} - {self.module}"
