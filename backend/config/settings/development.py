"""
Workshop Manager - Development Settings
"""
from .base import *

DEBUG = True

ALLOWED_HOSTS = ['localhost', '127.0.0.1', 'backend', '0.0.0.0']

# Development-specific CORS
CORS_ALLOW_ALL_ORIGINS = True

# Email backend for development
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# Disable password hashers for faster tests
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.MD5PasswordHasher',
]

# Debug toolbar (optional)
INTERNAL_IPS = ['127.0.0.1']

# Logging
LOGGING['loggers']['apps']['level'] = 'DEBUG'
