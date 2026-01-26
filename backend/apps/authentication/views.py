"""
Authentication Views
"""
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import logout as django_logout

from apps.users.models import User
from apps.users.serializers import UserSerializer
from .serializers import (
    CustomTokenObtainPairSerializer,
    LoginSerializer,
    GoogleAuthSerializer,
    PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer,
)


class LoginView(APIView):
    """
    User login endpoint.
    Returns JWT access and refresh tokens.
    Uses email-based authentication.
    """
    permission_classes = [AllowAny]
    
    def post(self, request, *args, **kwargs):
        import logging
        logger = logging.getLogger(__name__)
        
        # Debug logging
        logger.info(f"=== LOGIN ATTEMPT ===")
        logger.info(f"Request data: {request.data}")
        logger.info(f"Request content type: {request.content_type}")
        
        print(f"=== LOGIN DEBUG ===")
        print(f"Request data: {request.data}")
        print(f"Email: {request.data.get('email')}")
        print(f"Password provided: {'Yes' if request.data.get('password') else 'No'}")
        
        serializer = LoginSerializer(data=request.data, context={'request': request})
        
        if not serializer.is_valid():
            print(f"Serializer errors: {serializer.errors}")
            return Response({
                'success': False,
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': 'Invalid credentials',
                    'details': serializer.errors
                }
            }, status=status.HTTP_400_BAD_REQUEST)
        
        user = serializer.validated_data['user']
        print(f"User authenticated: {user.email}")
        
        # Generate tokens
        refresh = RefreshToken.for_user(user)
        
        # Add custom claims
        refresh['email'] = user.email
        refresh['role'] = user.role
        refresh['name'] = user.full_name
        
        return Response({
            'success': True,
            'message': 'Login successful',
            'data': {
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'user': {
                    'id': str(user.id),
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'role': user.role,
                }
            }
        })


class LogoutView(APIView):
    """
    User logout endpoint.
    Blacklists the refresh token.
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            
            return Response({
                'success': True,
                'message': 'Logout successful'
            })
        except Exception as e:
            return Response({
                'success': False,
                'error': {
                    'code': 'LOGOUT_FAILED',
                    'message': str(e)
                }
            }, status=status.HTTP_400_BAD_REQUEST)


class GoogleAuthView(APIView):
    """
    Google OAuth login endpoint.
    Creates user if not exists, returns JWT tokens.
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = GoogleAuthSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        google_data = serializer.validated_data['token']
        tenant_id = serializer.validated_data.get('tenant_id')
        
        email = google_data['email']
        
        # Find or create user
        try:
            user = User.objects.get(email=email)
            # Update Google ID if not set
            if not user.google_id:
                user.google_id = google_data['google_id']
                user.save()
        except User.DoesNotExist:
            # For existing tenants, create user
            # For new users, they need to register first
            return Response({
                'success': False,
                'error': {
                    'code': 'USER_NOT_FOUND',
                    'message': 'No account found with this email. Please register first.'
                }
            }, status=status.HTTP_404_NOT_FOUND)
        
        if not user.is_active:
            return Response({
                'success': False,
                'error': {
                    'code': 'ACCOUNT_DISABLED',
                    'message': 'Account is disabled.'
                }
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Generate tokens
        refresh = RefreshToken.for_user(user)
        
        # Add custom claims
        refresh['email'] = user.email
        refresh['role'] = user.role
        refresh['name'] = user.full_name
        
        return Response({
            'success': True,
            'message': 'Login successful',
            'data': {
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'user': UserSerializer(user).data
            }
        })


class PasswordResetRequestView(APIView):
    """
    Request password reset.
    Sends reset email to user.
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data['email']
        
        try:
            user = User.objects.get(email=email, is_active=True)
            # TODO: Generate reset token and send email
            # This will be implemented in Phase 6 with notifications
        except User.DoesNotExist:
            pass  # Don't reveal if email exists
        
        return Response({
            'success': True,
            'message': 'If an account exists with this email, a reset link has been sent.'
        })


class PasswordResetConfirmView(APIView):
    """
    Confirm password reset with token.
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # TODO: Validate token and reset password
        # This will be implemented in Phase 6 with notifications
        
        return Response({
            'success': True,
            'message': 'Password has been reset successfully.'
        })


class TokenRefreshAPIView(TokenRefreshView):
    """
    Refresh access token using refresh token.
    """
    
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        
        if response.status_code == 200:
            return Response({
                'success': True,
                'data': response.data
            })
        
        return response


class MeView(APIView):
    """
    Get current user info.
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        return Response({
            'success': True,
            'data': UserSerializer(request.user).data
        })
