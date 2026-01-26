"""
Authentication Serializers
"""
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import authenticate
from apps.users.models import User


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Custom token serializer that includes user info and tenant_id.
    """
    
    def validate(self, attrs):
        data = super().validate(attrs)
        
        # Add user info to response
        data['user'] = {
            'id': str(self.user.id),
            'email': self.user.email,
            'first_name': self.user.first_name,
            'last_name': self.user.last_name,
            'role': self.user.role,
        }
        
        return data
    
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        
        # Add custom claims
        token['email'] = user.email
        token['role'] = user.role
        token['name'] = user.full_name
        
        return token


class LoginSerializer(serializers.Serializer):
    """Serializer for user login."""
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    tenant_id = serializers.UUIDField(required=False)
    
    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')
        tenant_id = attrs.get('tenant_id')
        
        print(f"=== LoginSerializer.validate ===")
        print(f"Email received: {email}")
        print(f"Password received: {'*' * len(password) if password else 'None'}")
        
        if email and password:
            # For multi-tenant, we need to determine which tenant
            # This is handled by the TenantMiddleware
            user = authenticate(
                request=self.context.get('request'),
                email=email,
                password=password
            )
            
            print(f"authenticate() returned: {user}")
            
            if not user:
                # Try direct lookup for debugging
                from apps.users.models import User
                try:
                    db_user = User.objects.get(email=email)
                    print(f"User found in DB: {db_user.email}")
                    print(f"User is_active: {db_user.is_active}")
                    print(f"Password check: {db_user.check_password(password)}")
                except User.DoesNotExist:
                    print(f"User NOT found in DB with email: {email}")
                
                raise serializers.ValidationError('Invalid email or password.')
            
            if not user.is_active:
                raise serializers.ValidationError('Account is disabled.')
            
            attrs['user'] = user
            return attrs
        
        raise serializers.ValidationError('Email and password are required.')


class GoogleAuthSerializer(serializers.Serializer):
    """Serializer for Google OAuth login."""
    token = serializers.CharField()
    tenant_id = serializers.UUIDField(required=False)
    
    def validate_token(self, value):
        """Validate Google token and extract user info."""
        from google.oauth2 import id_token
        from google.auth.transport import requests
        from django.conf import settings
        
        try:
            idinfo = id_token.verify_oauth2_token(
                value,
                requests.Request(),
                settings.SOCIALACCOUNT_PROVIDERS['google']['APP']['client_id']
            )
            
            return {
                'email': idinfo['email'],
                'first_name': idinfo.get('given_name', ''),
                'last_name': idinfo.get('family_name', ''),
                'google_id': idinfo['sub'],
                'avatar': idinfo.get('picture', ''),
            }
        except Exception as e:
            raise serializers.ValidationError(f'Invalid Google token: {str(e)}')


class PasswordResetRequestSerializer(serializers.Serializer):
    """Serializer for password reset request."""
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    """Serializer for password reset confirmation."""
    token = serializers.CharField()
    password = serializers.CharField(min_length=8)
    password_confirm = serializers.CharField()
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({'password_confirm': 'Passwords do not match.'})
        return attrs


class RefreshTokenSerializer(serializers.Serializer):
    """Serializer for token refresh."""
    refresh = serializers.CharField()
