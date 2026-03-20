"""
Customers Admin - Phase 2
"""
from django.contrib import admin
from .models import Customer, CustomerNote, CustomerDocument, CustomerRetentionTracking


class CustomerNoteInline(admin.TabularInline):
    model = CustomerNote
    extra = 0
    readonly_fields = ['created_by', 'created_at']


class CustomerDocumentInline(admin.TabularInline):
    model = CustomerDocument
    extra = 0
    readonly_fields = ['uploaded_by', 'uploaded_at']


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = [
        'customer_number', 'display_name', 'customer_type', 
        'phone', 'email', 'is_active', 'is_blacklisted', 'created_at'
    ]
    list_filter = ['customer_type', 'is_active', 'is_blacklisted', 'is_corporate_account']
    search_fields = ['customer_number', 'first_name', 'last_name', 'email', 'phone', 'company_name']
    readonly_fields = ['customer_number', 'created_by', 'created_at', 'updated_at']
    inlines = [CustomerNoteInline, CustomerDocumentInline]
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('customer_number', 'customer_type', 'first_name', 'last_name')
        }),
        ('Company Info', {
            'fields': ('company_name', 'tax_id', 'contact_person'),
            'classes': ('collapse',),
        }),
        ('Contact', {
            'fields': ('email', 'phone', 'phone_secondary', 'preferred_contact_method')
        }),
        ('Address', {
            'fields': ('address_line_1', 'address_line_2', 'city', 'state', 'postal_code', 'country'),
            'classes': ('collapse',),
        }),
        ('Settings', {
            'fields': ('preferred_language', 'accepts_marketing', 'referral_source', 'notes')
        }),
        ('Status', {
            'fields': ('is_active', 'is_blacklisted', 'blacklist_reason')
        }),
        ('Portal Access', {
            'fields': ('has_portal_access', 'portal_user'),
            'classes': ('collapse',),
        }),
        ('Corporate Account', {
            'fields': ('is_corporate_account', 'credit_limit', 'payment_terms_days'),
            'classes': ('collapse',),
        }),
        ('Audit', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


@admin.register(CustomerNote)
class CustomerNoteAdmin(admin.ModelAdmin):
    list_display = ['customer', 'note_type', 'title', 'is_pinned', 'created_at']
    list_filter = ['note_type', 'is_pinned', 'is_follow_up_required']
    search_fields = ['customer__first_name', 'customer__last_name', 'title', 'content']


@admin.register(CustomerDocument)
class CustomerDocumentAdmin(admin.ModelAdmin):
    list_display = ['customer', 'document_type', 'name', 'expiry_date', 'uploaded_at']
    list_filter = ['document_type']
    search_fields = ['customer__first_name', 'customer__last_name', 'name']


@admin.register(CustomerRetentionTracking)
class CustomerRetentionTrackingAdmin(admin.ModelAdmin):
    list_display = [
        'customer', 'last_visit_date', 'visits_last_12_months',
        'is_active', 'next_service_due', 'created_at'
    ]
    list_filter = ['is_active', 'created_at']
    search_fields = ['customer__first_name', 'customer__last_name', 'customer__email']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Customer', {
            'fields': ('customer', 'vehicle')
        }),
        ('Metrics', {
            'fields': ('last_visit_date', 'visits_last_12_months', 'is_active')
        }),
        ('Service', {
            'fields': ('next_service_due',)
        }),
        ('Reminders', {
            'fields': ('reminder_sent_at',)
        }),
        ('Audit', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
