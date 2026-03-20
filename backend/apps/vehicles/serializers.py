"""
Vehicles Serializers - Phase 2
"""
from rest_framework import serializers
from .models import Vehicle, VehiclePhoto, DamageMarker, VehicleDocument


class VehiclePhotoSerializer(serializers.ModelSerializer):
    """Serializer for vehicle photos."""
    
    class Meta:
        model = VehiclePhoto
        fields = [
            'id', 'vehicle', 'photo_type', 'photo_url', 'thumbnail_url',
            'description', 'job', 'uploaded_by', 'uploaded_at'
        ]
        read_only_fields = ['id', 'uploaded_by', 'uploaded_at']


class DamageMarkerSerializer(serializers.ModelSerializer):
    """Serializer for damage markers on vehicle SVG."""
    marked_by_name = serializers.CharField(source='marked_by.full_name', read_only=True)
    
    class Meta:
        model = DamageMarker
        fields = [
            'id', 'vehicle', 'view', 'x_position', 'y_position',
            'damage_type', 'severity', 'severity_color', 'description',
            'photos', 'job',
            'is_repaired', 'repaired_job', 'repaired_at',
            'is_pre_existing', 'acknowledged_by_customer',
            'marked_by', 'marked_by_name', 'marked_at', 'updated_at'
        ]
        read_only_fields = ['id', 'marked_by', 'marked_at', 'updated_at', 'severity_color']


class VehicleDocumentSerializer(serializers.ModelSerializer):
    """Serializer for vehicle documents."""
    
    class Meta:
        model = VehicleDocument
        fields = [
            'id', 'vehicle', 'document_type', 'name', 'file_url',
            'file_size', 'mime_type', 'expiry_date', 'expiry_reminder_sent',
            'uploaded_by', 'uploaded_at'
        ]
        read_only_fields = ['id', 'uploaded_by', 'uploaded_at']


class VehicleListSerializer(serializers.ModelSerializer):
    """Simplified serializer for vehicle lists."""
    customer_name = serializers.CharField(source='customer.display_name', read_only=True)
    active_jobs_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Vehicle
        fields = [
            'id', 'license_plate', 'vin',
            'make', 'model', 'year', 'color',
            'customer', 'customer_name',
            'current_mileage', 'mileage_unit',
            'active_jobs_count',
            'is_active', 'created_at'
        ]
    
    def get_active_jobs_count(self, obj):
        return obj.get_active_jobs().count()


class VehicleDetailSerializer(serializers.ModelSerializer):
    """Full serializer for vehicle detail view."""
    customer_name = serializers.CharField(source='customer.display_name', read_only=True)
    customer_phone = serializers.CharField(source='customer.phone', read_only=True)
    photos = VehiclePhotoSerializer(many=True, read_only=True)
    damage_markers = DamageMarkerSerializer(many=True, read_only=True)
    documents = VehicleDocumentSerializer(many=True, read_only=True)
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)
    service_history_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Vehicle
        fields = [
            'id', 'customer', 'customer_name', 'customer_phone',
            'license_plate', 'vin',
            'make', 'model', 'year', 'color',
            'engine_type', 'engine_size', 'transmission', 'fuel_type', 'drive_type',
            'body_type', 'doors', 'seats',
            'current_mileage', 'mileage_unit', 'last_service_date', 'last_service_mileage',
            'insurance_company', 'insurance_policy_number', 'insurance_expiry',
            'registration_expiry', 'registration_emirate',
            'vin_decoded_data', 'vin_decoded_at',
            'notes', 'is_active',
            'photos', 'damage_markers', 'documents',
            'service_history_count',
            'created_by', 'created_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at', 'vin_decoded_data', 'vin_decoded_at']
    
    def get_service_history_count(self, obj):
        return obj.get_service_history().count()


class VehicleCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating vehicles."""
    
    class Meta:
        model = Vehicle
        fields = [
            'id',
            'customer', 'license_plate', 'vin',
            'make', 'model', 'year', 'color',
            'engine_type', 'engine_size', 'transmission', 'fuel_type', 'drive_type',
            'body_type', 'doors', 'seats',
            'current_mileage', 'mileage_unit',
            'insurance_company', 'insurance_policy_number', 'insurance_expiry',
            'registration_expiry', 'registration_emirate',
            'notes', 'is_active',
        ]
        read_only_fields = ['id']
    
    def validate_license_plate(self, value):
        """Validate license plate uniqueness."""
        instance = self.instance
        if Vehicle.objects.filter(license_plate=value).exclude(pk=instance.pk if instance else None).exists():
            raise serializers.ValidationError("A vehicle with this license plate already exists.")
        return value.upper()
    
    def validate_vin(self, value):
        """Validate VIN format."""
        if value:
            value = value.upper().strip()
            if len(value) != 17:
                raise serializers.ValidationError("VIN must be exactly 17 characters.")
        return value
    
    def validate_year(self, value):
        """Validate year is reasonable."""
        from django.utils import timezone
        current_year = timezone.now().year
        if value < 1900 or value > current_year + 1:
            raise serializers.ValidationError(f"Year must be between 1900 and {current_year + 1}.")
        return value


class VINDecodeSerializer(serializers.Serializer):
    """Serializer for VIN decode request."""
    vin = serializers.CharField(max_length=17, min_length=17)
    
    def validate_vin(self, value):
        return value.upper().strip()


class VINDecodeResponseSerializer(serializers.Serializer):
    """Serializer for VIN decode response."""
    make = serializers.CharField()
    model = serializers.CharField()
    year = serializers.IntegerField()
    body_type = serializers.CharField(required=False)
    engine_type = serializers.CharField(required=False)
    engine_size = serializers.CharField(required=False)
    transmission = serializers.CharField(required=False)
    fuel_type = serializers.CharField(required=False)
    drive_type = serializers.CharField(required=False)
    doors = serializers.IntegerField(required=False)
    raw_data = serializers.DictField(required=False)
