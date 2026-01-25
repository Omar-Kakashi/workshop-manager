"""
Operations Admin - Phase 2
Job Cards, Quotes, Inspections, QC, Bays, Appointments
"""
from django.contrib import admin
from .models import (
    ServiceCategory, ServiceType,
    BayType, Bay,
    JobCard, JobServiceLine, JobStatusHistory,
    InspectionTemplate, InspectionCategory, InspectionItem,
    Inspection, InspectionResult, InspectionPhoto,
    Quote, QuoteItem, QuoteApprovalLog,
    JobAssignment, BayAssignment, TimeEntry,
    QCTemplate, QCItem, QCCheck, QCItemResult, DeliveryChecklist,
    TimeSlot, Appointment,
)


# ============================================================
# SERVICE & BAY
# ============================================================

class ServiceTypeInline(admin.TabularInline):
    model = ServiceType
    extra = 0


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'color', 'is_active', 'sort_order']
    list_filter = ['is_active']
    search_fields = ['name', 'code']
    inlines = [ServiceTypeInline]


@admin.register(ServiceType)
class ServiceTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'code', 'default_duration_hours', 'flat_rate_price', 'is_active']
    list_filter = ['category', 'skill_required', 'is_active']
    search_fields = ['name', 'code']


@admin.register(BayType)
class BayTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'color', 'is_active']
    list_filter = ['is_active']


@admin.register(Bay)
class BayAdmin(admin.ModelAdmin):
    list_display = ['name', 'bay_type', 'current_status', 'is_operational', 'current_job', 'sort_order']
    list_filter = ['bay_type', 'current_status', 'is_operational']
    search_fields = ['name', 'code']


# ============================================================
# JOB CARD
# ============================================================

class JobServiceLineInline(admin.TabularInline):
    model = JobServiceLine
    extra = 0


class JobStatusHistoryInline(admin.TabularInline):
    model = JobStatusHistory
    extra = 0
    readonly_fields = ['from_status', 'to_status', 'changed_by', 'changed_at']


class JobAssignmentInline(admin.TabularInline):
    model = JobAssignment
    extra = 0


class BayAssignmentInline(admin.TabularInline):
    model = BayAssignment
    extra = 0


class TimeEntryInline(admin.TabularInline):
    model = TimeEntry
    extra = 0


@admin.register(JobCard)
class JobCardAdmin(admin.ModelAdmin):
    list_display = [
        'job_number', 'status', 'priority', 'department',
        'customer', 'vehicle', 'service_type',
        'promised_date', 'created_at'
    ]
    list_filter = ['status', 'priority', 'department', 'service_type', 'is_warranty_work', 'is_insurance_claim']
    search_fields = ['job_number', 'customer__first_name', 'customer__last_name', 'vehicle__license_plate']
    readonly_fields = ['job_number', 'created_by', 'created_at', 'updated_at']
    autocomplete_fields = ['customer', 'vehicle']
    inlines = [JobServiceLineInline, JobAssignmentInline, BayAssignmentInline, TimeEntryInline, JobStatusHistoryInline]
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Job Info', {
            'fields': ('job_number', 'status', 'priority', 'department', 'service_type')
        }),
        ('Customer & Vehicle', {
            'fields': ('customer', 'vehicle', 'current_mileage_in', 'current_mileage_out', 'fuel_level_in', 'fuel_level_out')
        }),
        ('Request & Diagnosis', {
            'fields': ('customer_request', 'diagnosis', 'internal_notes')
        }),
        ('Time Estimates', {
            'fields': ('estimated_hours', 'actual_hours', 'estimated_completion', 'promised_date', 'actual_completion')
        }),
        ('Inspection', {
            'fields': ('requires_inspection', 'inspection_type', 'inspection_completed'),
            'classes': ('collapse',),
        }),
        ('Road Test', {
            'fields': ('requires_road_test', 'road_test_completed', 'road_test_notes'),
            'classes': ('collapse',),
        }),
        ('Warranty', {
            'fields': ('is_warranty_work', 'warranty_reference', 'warranty_notes'),
            'classes': ('collapse',),
        }),
        ('Insurance', {
            'fields': ('is_insurance_claim', 'insurance_company', 'insurance_claim_number', 'insurance_approved_amount'),
            'classes': ('collapse',),
        }),
        ('Customer Sign-off', {
            'fields': ('valuables_declaration', 'customer_signature', 'customer_signed_at'),
            'classes': ('collapse',),
        }),
        ('Staff', {
            'fields': ('reception_by', 'advisor_by', 'assigned_technicians')
        }),
        ('Timestamps', {
            'fields': ('checked_in_at', 'work_started_at', 'work_completed_at', 'delivered_at'),
            'classes': ('collapse',),
        }),
        ('Audit', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


@admin.register(JobServiceLine)
class JobServiceLineAdmin(admin.ModelAdmin):
    list_display = ['job', 'service_type', 'description', 'status', 'assigned_technician', 'estimated_hours']
    list_filter = ['status', 'service_type']


@admin.register(JobStatusHistory)
class JobStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ['job', 'from_status', 'to_status', 'changed_by', 'changed_at']
    list_filter = ['to_status']
    readonly_fields = ['job', 'from_status', 'to_status', 'changed_by', 'changed_at']


# ============================================================
# INSPECTION
# ============================================================

class InspectionCategoryInline(admin.TabularInline):
    model = InspectionCategory
    extra = 0


class InspectionItemInline(admin.TabularInline):
    model = InspectionItem
    extra = 0


@admin.register(InspectionTemplate)
class InspectionTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'template_type', 'is_default', 'is_active']
    list_filter = ['template_type', 'is_default', 'is_active']
    inlines = [InspectionCategoryInline]


@admin.register(InspectionCategory)
class InspectionCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'template', 'sort_order', 'is_active']
    list_filter = ['template', 'is_active']
    inlines = [InspectionItemInline]


@admin.register(InspectionItem)
class InspectionItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'code', 'sort_order', 'is_active']
    list_filter = ['category__template', 'is_active']


class InspectionResultInline(admin.TabularInline):
    model = InspectionResult
    extra = 0


class InspectionPhotoInline(admin.TabularInline):
    model = InspectionPhoto
    extra = 0


@admin.register(Inspection)
class InspectionAdmin(admin.ModelAdmin):
    list_display = ['job', 'inspection_type', 'template', 'status', 'inspector', 'completed_at']
    list_filter = ['inspection_type', 'status']
    inlines = [InspectionResultInline, InspectionPhotoInline]


# ============================================================
# QUOTES
# ============================================================

class QuoteItemInline(admin.TabularInline):
    model = QuoteItem
    extra = 0


class QuoteApprovalLogInline(admin.TabularInline):
    model = QuoteApprovalLog
    extra = 0
    readonly_fields = ['action', 'action_by', 'action_at']


@admin.register(Quote)
class QuoteAdmin(admin.ModelAdmin):
    list_display = [
        'quote_number', 'job', 'status', 'revision_number',
        'is_supplementary', 'total', 'created_at'
    ]
    list_filter = ['status', 'is_supplementary']
    search_fields = ['quote_number', 'job__job_number']
    readonly_fields = ['quote_number', 'approval_token', 'created_by', 'created_at', 'updated_at']
    inlines = [QuoteItemInline, QuoteApprovalLogInline]


@admin.register(QuoteItem)
class QuoteItemAdmin(admin.ModelAdmin):
    list_display = ['quote', 'item_type', 'description', 'quantity', 'unit_price', 'total', 'is_approved']
    list_filter = ['item_type', 'is_approved']


# ============================================================
# QC
# ============================================================

class QCItemInline(admin.TabularInline):
    model = QCItem
    extra = 0


@admin.register(QCTemplate)
class QCTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_default', 'is_active']
    list_filter = ['is_default', 'is_active']
    inlines = [QCItemInline]


class QCItemResultInline(admin.TabularInline):
    model = QCItemResult
    extra = 0


@admin.register(QCCheck)
class QCCheckAdmin(admin.ModelAdmin):
    list_display = ['job', 'status', 'round_number', 'inspector', 'completed_at']
    list_filter = ['status', 'road_test_required']
    inlines = [QCItemResultInline]


@admin.register(DeliveryChecklist)
class DeliveryChecklistAdmin(admin.ModelAdmin):
    list_display = [
        'job', 'vehicle_washed', 'keys_returned', 
        'customer_satisfied', 'completed_by', 'completed_at'
    ]


# ============================================================
# TIME TRACKING & ASSIGNMENTS
# ============================================================

@admin.register(JobAssignment)
class JobAssignmentAdmin(admin.ModelAdmin):
    list_display = ['job', 'technician', 'status', 'estimated_hours', 'actual_hours', 'assigned_at']
    list_filter = ['status']


@admin.register(BayAssignment)
class BayAssignmentAdmin(admin.ModelAdmin):
    list_display = ['job', 'bay', 'started_at', 'ended_at', 'duration_minutes']


@admin.register(TimeEntry)
class TimeEntryAdmin(admin.ModelAdmin):
    list_display = ['job', 'technician', 'clock_in', 'clock_out', 'duration_minutes', 'entry_type', 'is_billable']
    list_filter = ['entry_type', 'is_billable', 'technician']
    date_hierarchy = 'clock_in'


# ============================================================
# APPOINTMENTS
# ============================================================

@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ['day_of_week', 'start_time', 'end_time', 'slot_duration_minutes', 'max_appointments', 'is_active']
    list_filter = ['day_of_week', 'is_active']


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['customer', 'vehicle', 'appointment_date', 'appointment_time', 'status', 'service_type']
    list_filter = ['status', 'appointment_date']
    search_fields = ['customer__first_name', 'customer__last_name', 'vehicle__license_plate']
    date_hierarchy = 'appointment_date'
