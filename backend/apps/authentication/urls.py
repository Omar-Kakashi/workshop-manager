"""
Authentication URLs
"""
from django.urls import path
from .views import (
    LoginView,
    LogoutView,
    GoogleAuthView,
    PasswordResetRequestView,
    PasswordResetConfirmView,
    TokenRefreshAPIView,
    MeView,
)

urlpatterns = [
    # JWT Authentication
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('refresh/', TokenRefreshAPIView.as_view(), name='token-refresh'),
    
    # Google OAuth
    path('google/', GoogleAuthView.as_view(), name='google-auth'),
    
    # Password Reset
    path('password-reset/', PasswordResetRequestView.as_view(), name='password-reset-request'),
    path('password-reset/confirm/', PasswordResetConfirmView.as_view(), name='password-reset-confirm'),
    
    # Current User
    path('me/', MeView.as_view(), name='me'),
]
