"""
Vehicles Admin - Phase 2
"""
from django.contrib import admin
from .models import Vehicle, VehiclePhoto, DamageMarker, VehicleDocument


class VehiclePhotoInline(admin.TabularInline):
    model = VehiclePhoto
    extra = 0
    readonly_fields = ['uploaded_by', 'uploaded_at']


class DamageMarkerInline(admin.TabularInline):
    model = DamageMarker
    extra = 0
    readonly_fields = ['marked_by', 'marked_at']


class VehicleDocumentInline(admin.TabularInline):
    model = VehicleDocument
    extra = 0
    readonly_fields = ['uploaded_by', 'uploaded_at']


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = [
        'license_plate', 'make', 'model', 'year', 'color',
        'customer', 'current_mileage', 'is_active'
    ]
    list_filter = ['make', 'fuel_type', 'transmission', 'is_active']
    search_fields = ['license_plate', 'vin', 'make', 'model', 'customer__first_name', 'customer__last_name']
    readonly_fields = ['vin_decoded_data', 'vin_decoded_at', 'created_by', 'created_at', 'updated_at']
    inlines = [VehiclePhotoInline, DamageMarkerInline, VehicleDocumentInline]
    autocomplete_fields = ['customer']
    
    fieldsets = (
        ('Vehicle Info', {
            'fields': ('customer', 'license_plate', 'vin', 'make', 'model', 'year', 'color')
        }),
        ('Technical', {
            'fields': ('engine_type', 'engine_size', 'transmission', 'fuel_type', 'drive_type', 'body_type', 'doors', 'seats'),
            'classes': ('collapse',),
        }),
        ('Mileage', {
            'fields': ('current_mileage', 'mileage_unit', 'last_service_date', 'last_service_mileage')
        }),
        ('Insurance & Registration', {
            'fields': ('insurance_company', 'insurance_policy_number', 'insurance_expiry', 'registration_expiry', 'registration_emirate'),
            'classes': ('collapse',),
        }),
        ('VIN Decode', {
            'fields': ('vin_decoded_data', 'vin_decoded_at'),
            'classes': ('collapse',),
        }),
        ('Notes', {
            'fields': ('notes', 'is_active')
        }),
        ('Audit', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


@admin.register(VehiclePhoto)
class VehiclePhotoAdmin(admin.ModelAdmin):
    list_display = ['vehicle', 'photo_type', 'description', 'uploaded_at']
    list_filter = ['photo_type']


@admin.register(DamageMarker)
class DamageMarkerAdmin(admin.ModelAdmin):
    list_display = ['vehicle', 'view', 'damage_type', 'severity', 'is_repaired', 'is_pre_existing', 'marked_at']
    list_filter = ['view', 'damage_type', 'severity', 'is_repaired', 'is_pre_existing']


@admin.register(VehicleDocument)
class VehicleDocumentAdmin(admin.ModelAdmin):
    list_display = ['vehicle', 'document_type', 'name', 'expiry_date', 'uploaded_at']
    list_filter = ['document_type']
