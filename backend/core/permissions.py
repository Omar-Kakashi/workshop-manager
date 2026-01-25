"""
Custom Permissions for Workshop Manager
"""
from rest_framework import permissions


class IsOwnerOrManager(permissions.BasePermission):
    """
    Permission for owner or manager roles.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.user.role in ['owner', 'manager'] or request.user.is_superuser


class IsOwner(permissions.BasePermission):
    """
    Permission for owner role only.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.user.role == 'owner' or request.user.is_superuser


class IsSelfOrAdmin(permissions.BasePermission):
    """
    Permission for user to access their own data or admin access.
    """
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Admin or owner can access any
        if request.user.is_superuser or request.user.role == 'owner':
            return True
        
        # Check if user is accessing their own data
        if hasattr(obj, 'id') and obj.id == request.user.id:
            return True
        
        return False


class IsServiceAdvisorOrAbove(permissions.BasePermission):
    """
    Permission for service advisor, manager, or owner roles.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.user.role in ['owner', 'manager', 'advisor'] or request.user.is_superuser


class IsEngineerOrAbove(permissions.BasePermission):
    """
    Permission for engineer, manager, or owner roles.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.user.role in ['owner', 'manager', 'engineer'] or request.user.is_superuser


class IsAccountant(permissions.BasePermission):
    """
    Permission for accountant, manager, or owner roles.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.user.role in ['owner', 'manager', 'accountant'] or request.user.is_superuser


class IsHR(permissions.BasePermission):
    """
    Permission for HR, manager, or owner roles.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.user.role in ['owner', 'manager', 'hr'] or request.user.is_superuser


class IsQualityControl(permissions.BasePermission):
    """
    Permission for QC, manager, or owner roles.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.user.role in ['owner', 'manager', 'qc'] or request.user.is_superuser


class IsTechnician(permissions.BasePermission):
    """
    Permission for technician or above roles.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        # Technicians and all above can access
        return request.user.role in ['owner', 'manager', 'engineer', 'technician'] or request.user.is_superuser


class IsWorkshopStaff(permissions.BasePermission):
    """
    Permission for any workshop staff (not customer).
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.user.role != 'customer'


class IsCustomer(permissions.BasePermission):
    """
    Permission for customer role.
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.user.role == 'customer'


class ReadOnly(permissions.BasePermission):
    """
    Read-only permission.
    """
    
    def has_permission(self, request, view):
        return request.method in permissions.SAFE_METHODS
