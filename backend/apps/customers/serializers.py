"""
Customers Serializers - Phase 2
"""
from rest_framework import serializers
from .models import Customer, CustomerNote, CustomerDocument


class CustomerNoteSerializer(serializers.ModelSerializer):
    """Serializer for customer notes."""
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)
    
    class Meta:
        model = CustomerNote
        fields = [
            'id', 'customer', 'note_type', 'title', 'content',
            'is_follow_up_required', 'follow_up_date', 'follow_up_completed',
            'is_pinned', 'is_private',
            'created_by', 'created_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']


class CustomerDocumentSerializer(serializers.ModelSerializer):
    """Serializer for customer documents."""
    uploaded_by_name = serializers.CharField(source='uploaded_by.full_name', read_only=True)
    
    class Meta:
        model = CustomerDocument
        fields = [
            'id', 'customer', 'document_type', 'name', 'file_url',
            'file_size', 'mime_type', 'expiry_date', 'expiry_reminder_sent',
            'uploaded_by', 'uploaded_by_name', 'uploaded_at'
        ]
        read_only_fields = ['id', 'uploaded_by', 'uploaded_at']


class CustomerListSerializer(serializers.ModelSerializer):
    """Simplified serializer for customer lists."""
    vehicle_count = serializers.SerializerMethodField()
    job_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Customer
        fields = [
            'id', 'customer_number', 'customer_type',
            'first_name', 'last_name', 'display_name',
            'email', 'phone', 'company_name',
            'is_active', 'is_blacklisted',
            'vehicle_count', 'job_count',
            'created_at'
        ]
    
    def get_vehicle_count(self, obj):
        return obj.vehicles.count()
    
    def get_job_count(self, obj):
        return obj.jobs.count()


class CustomerDetailSerializer(serializers.ModelSerializer):
    """Full serializer for customer detail view."""
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)
    notes = CustomerNoteSerializer(source='customer_notes', many=True, read_only=True)
    documents = CustomerDocumentSerializer(many=True, read_only=True)
    vehicle_count = serializers.SerializerMethodField()
    job_count = serializers.SerializerMethodField()
    total_spent = serializers.SerializerMethodField()
    
    class Meta:
        model = Customer
        fields = [
            'id', 'customer_number', 'customer_type',
            'first_name', 'last_name', 'full_name', 'display_name',
            'email', 'phone', 'phone_secondary',
            'company_name', 'tax_id', 'contact_person',
            'address_line_1', 'address_line_2', 'city', 'state', 'postal_code', 'country',
            'preferred_language', 'preferred_contact_method',
            'accepts_marketing', 'referral_source',
            'notes',
            'is_active', 'is_blacklisted', 'blacklist_reason',
            'has_portal_access', 'portal_user',
            'is_corporate_account', 'credit_limit', 'payment_terms_days',
            'vehicle_count', 'job_count', 'total_spent',
            'documents',
            'created_by', 'created_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'customer_number', 'created_by', 'created_at', 'updated_at']
    
    def get_vehicle_count(self, obj):
        return obj.vehicles.count()
    
    def get_job_count(self, obj):
        return obj.jobs.count()
    
    def get_total_spent(self, obj):
        return str(obj.get_total_spent())


class CustomerCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating customers."""
    
    class Meta:
        model = Customer
        fields = [
            'customer_type',
            'first_name', 'last_name',
            'email', 'phone', 'phone_secondary',
            'company_name', 'tax_id', 'contact_person',
            'address_line_1', 'address_line_2', 'city', 'state', 'postal_code', 'country',
            'preferred_language', 'preferred_contact_method',
            'accepts_marketing', 'referral_source',
            'notes',
            'is_active', 'is_blacklisted', 'blacklist_reason',
            'is_corporate_account', 'credit_limit', 'payment_terms_days',
        ]
    
    def validate_phone(self, value):
        """Validate phone number format."""
        # Remove spaces and dashes
        cleaned = value.replace(' ', '').replace('-', '')
        if not cleaned:
            raise serializers.ValidationError("Phone number is required.")
        return cleaned
    
    def validate(self, data):
        """Validate company fields for company customers."""
        if data.get('customer_type') == 'company':
            if not data.get('company_name'):
                raise serializers.ValidationError({
                    'company_name': 'Company name is required for company customers.'
                })
        return data
