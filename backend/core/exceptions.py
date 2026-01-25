"""
Custom Exception Handler for Workshop Manager API

Provides consistent error response format across all endpoints.
"""
from rest_framework.views import exception_handler
from rest_framework.exceptions import APIException
from rest_framework import status
from django.http import Http404
from django.core.exceptions import PermissionDenied, ValidationError


def custom_exception_handler(exc, context):
    """
    Custom exception handler that returns consistent error responses.
    
    Response format:
    {
        "success": false,
        "error": {
            "code": "ERROR_CODE",
            "message": "Human readable message",
            "details": {} or []  # Optional additional details
        }
    }
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)
    
    if response is not None:
        error_response = {
            'success': False,
            'error': {
                'code': _get_error_code(exc),
                'message': _get_error_message(exc, response),
                'details': _get_error_details(exc, response),
            }
        }
        response.data = error_response
    
    return response


def _get_error_code(exc):
    """Get a standardized error code for the exception."""
    error_codes = {
        'NotAuthenticated': 'AUTHENTICATION_REQUIRED',
        'AuthenticationFailed': 'AUTHENTICATION_FAILED',
        'PermissionDenied': 'PERMISSION_DENIED',
        'NotFound': 'NOT_FOUND',
        'MethodNotAllowed': 'METHOD_NOT_ALLOWED',
        'ValidationError': 'VALIDATION_ERROR',
        'Throttled': 'RATE_LIMIT_EXCEEDED',
    }
    
    exc_class = exc.__class__.__name__
    return error_codes.get(exc_class, 'SERVER_ERROR')


def _get_error_message(exc, response):
    """Get a human-readable error message."""
    if hasattr(exc, 'detail'):
        if isinstance(exc.detail, str):
            return exc.detail
        elif isinstance(exc.detail, dict):
            # Get first error message
            for key, value in exc.detail.items():
                if isinstance(value, list) and value:
                    return str(value[0])
                return str(value)
        elif isinstance(exc.detail, list) and exc.detail:
            return str(exc.detail[0])
    
    return str(exc)


def _get_error_details(exc, response):
    """Get additional error details for validation errors."""
    if hasattr(exc, 'detail'):
        if isinstance(exc.detail, dict):
            return exc.detail
        elif isinstance(exc.detail, list):
            return exc.detail
    
    return None


# ===========================================
# Custom Exceptions
# ===========================================

class TenantNotFoundError(APIException):
    """Raised when tenant cannot be identified."""
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'Tenant not found or inactive.'
    default_code = 'TENANT_NOT_FOUND'


class TenantRequiredError(APIException):
    """Raised when tenant is required but not provided."""
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'Tenant identification required.'
    default_code = 'TENANT_REQUIRED'


class InsufficientPermissionError(APIException):
    """Raised when user lacks required permissions."""
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = 'You do not have permission to perform this action.'
    default_code = 'INSUFFICIENT_PERMISSION'


class SubscriptionRequiredError(APIException):
    """Raised when feature requires higher subscription tier."""
    status_code = status.HTTP_402_PAYMENT_REQUIRED
    default_detail = 'This feature requires a higher subscription tier.'
    default_code = 'SUBSCRIPTION_REQUIRED'


class QuotaExceededError(APIException):
    """Raised when tenant exceeds usage quota."""
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    default_detail = 'You have exceeded your usage quota.'
    default_code = 'QUOTA_EXCEEDED'


class BusinessRuleViolationError(APIException):
    """Raised when a business rule is violated."""
    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    default_detail = 'Operation violates business rules.'
    default_code = 'BUSINESS_RULE_VIOLATION'
