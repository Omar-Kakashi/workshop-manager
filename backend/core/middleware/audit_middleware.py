"""
Audit Middleware

Captures user information for audit logging.
"""
import threading

# Thread-local storage for current user
_audit_locals = threading.local()


def get_current_user():
    """Get the current user from thread-local storage."""
    return getattr(_audit_locals, 'user', None)


def set_current_user(user):
    """Set the current user in thread-local storage."""
    _audit_locals.user = user


def get_request_ip():
    """Get the request IP from thread-local storage."""
    return getattr(_audit_locals, 'ip', None)


def set_request_ip(ip):
    """Set the request IP in thread-local storage."""
    _audit_locals.ip = ip


class AuditMiddleware:
    """
    Middleware to capture user and request information for audit logging.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Set current user for audit
        if hasattr(request, 'user') and request.user.is_authenticated:
            set_current_user(request.user)
        else:
            set_current_user(None)
        
        # Set request IP
        ip = self._get_client_ip(request)
        set_request_ip(ip)
        
        response = self.get_response(request)
        
        return response
    
    def _get_client_ip(self, request):
        """Extract client IP from request headers."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
