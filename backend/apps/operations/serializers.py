"""
Operations Serializers - Phase 2
Core job card, quote, inspection, QC serializers
"""
from rest_framework import serializers
from django.utils import timezone
from .models import (
    ServiceCategory, ServiceType,
    BayType, Bay,
    JobCard, JobServiceLine, JobStatusHistory,
    InspectionTemplate, InspectionCategory, InspectionItem,
    Inspection, InspectionResult, InspectionPhoto,
    Quote, QuoteItem, QuoteApprovalLog,
    JobAssignment, BayAssignment, TimeEntry,
    QCTemplate, QCItem, QCCheck, QCItemResult, DeliveryChecklist,
    TimeSlot, Appointment, QuickCSSurvey,
    ProductionGroup, GroupMembership, ProductionObjective,
)


# ============================================================
# SERVICE CATEGORIES & TYPES
# ============================================================

class ServiceTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceType
        fields = [
            'id', 'category', 'name', 'name_ar', 'code',
            'description', 'default_duration_hours',
            'flat_rate_price', 'hourly_rate',
            'requires_inspection', 'requires_road_test',
            'skill_required', 'is_active', 'sort_order'
        ]


class ServiceCategorySerializer(serializers.ModelSerializer):
    service_types = ServiceTypeSerializer(many=True, read_only=True)
    
    class Meta:
        model = ServiceCategory
        fields = [
            'id', 'name', 'name_ar', 'code', 'description',
            'color', 'icon', 'is_active', 'sort_order',
            'service_types'
        ]


# ============================================================
# BAY MANAGEMENT
# ============================================================

class BayTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = BayType
        fields = [
            'id', 'name', 'name_ar', 'code', 'description',
            'capabilities', 'color', 'is_active'
        ]


class BaySerializer(serializers.ModelSerializer):
    bay_type_name = serializers.CharField(source='bay_type.name', read_only=True)
    current_job_info = serializers.SerializerMethodField()
    
    class Meta:
        model = Bay
        fields = [
            'id', 'bay_type', 'bay_type_name', 'name', 'code',
            'description', 'location', 'capacity',
            'current_status', 'current_job', 'current_job_info',
            'is_operational', 'out_of_service_reason', 'out_of_service_until',
            'hourly_rate', 'is_active', 'sort_order'
        ]
    
    def get_current_job_info(self, obj):
        if obj.current_job:
            return {
                'id': obj.current_job.id,
                'job_number': obj.current_job.job_number,
                'vehicle': f"{obj.current_job.vehicle.make} {obj.current_job.vehicle.model}",
                'license_plate': obj.current_job.vehicle.license_plate,
            }
        return None


class BayAvailabilitySerializer(serializers.Serializer):
    """Serializer for bay availability in Gantt chart."""
    id = serializers.UUIDField()
    name = serializers.CharField()
    bay_type = serializers.CharField()
    color = serializers.CharField()
    assignments = serializers.ListField(child=serializers.DictField())


# ============================================================
# JOB CARD
# ============================================================

class JobServiceLineSerializer(serializers.ModelSerializer):
    technician_name = serializers.CharField(source='assigned_technician.full_name', read_only=True)
    service_type_name = serializers.CharField(source='service_type.name', read_only=True)
    
    class Meta:
        model = JobServiceLine
        fields = [
            'id', 'job', 'service_type', 'service_type_name',
            'description', 'status', 'sequence_order',
            'assigned_technician', 'technician_name',
            'estimated_hours', 'actual_hours',
            'labor_rate_type', 'labor_rate', 'labor_total',
            'notes', 'started_at', 'completed_at', 'created_at'
        ]
        read_only_fields = ['id', 'labor_total', 'created_at']


class JobStatusHistorySerializer(serializers.ModelSerializer):
    changed_by_name = serializers.CharField(source='changed_by.full_name', read_only=True)
    
    class Meta:
        model = JobStatusHistory
        fields = [
            'id', 'job', 'from_status', 'to_status',
            'reason', 'notes', 'changed_by', 'changed_by_name', 'changed_at'
        ]


class JobCardListSerializer(serializers.ModelSerializer):
    """Simplified serializer for job lists."""
    customer_name = serializers.CharField(source='customer.display_name', read_only=True)
    vehicle_info = serializers.SerializerMethodField()
    assigned_technicians = serializers.SerializerMethodField()
    current_bay = serializers.SerializerMethodField()
    
    class Meta:
        model = JobCard
        fields = [
            'id', 'job_number', 'status', 'priority', 'department',
            'customer', 'customer_name',
            'vehicle', 'vehicle_info',
            'customer_request', 'service_type',
            'estimated_completion', 'promised_date',
            'assigned_technicians', 'current_bay',
            'created_at'
        ]
    
    def get_vehicle_info(self, obj):
        return {
            'id': obj.vehicle.id,
            'license_plate': obj.vehicle.license_plate,
            'make': obj.vehicle.make,
            'model': obj.vehicle.model,
            'year': obj.vehicle.year,
            'color': obj.vehicle.color,
        }
    
    def get_assigned_technicians(self, obj):
        techs = obj.assigned_technicians.all()
        return [{'id': t.id, 'name': t.full_name} for t in techs]
    
    def get_current_bay(self, obj):
        assignment = obj.bay_assignments.filter(ended_at__isnull=True).first()
        if assignment:
            return {'id': assignment.bay.id, 'name': assignment.bay.name}
        return None


class JobCardDetailSerializer(serializers.ModelSerializer):
    """Full serializer for job card detail."""
    customer_name = serializers.CharField(source='customer.display_name', read_only=True)
    customer_phone = serializers.CharField(source='customer.phone', read_only=True)
    vehicle_info = serializers.SerializerMethodField()
    service_lines = JobServiceLineSerializer(many=True, read_only=True)
    status_history = JobStatusHistorySerializer(many=True, read_only=True)
    assigned_technicians = serializers.SerializerMethodField()
    current_bay = serializers.SerializerMethodField()
    reception_by_name = serializers.CharField(source='reception_by.full_name', read_only=True)
    advisor_by_name = serializers.CharField(source='advisor_by.full_name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)
    quotes = serializers.SerializerMethodField()
    inspections = serializers.SerializerMethodField()
    time_entries_summary = serializers.SerializerMethodField()
    
    class Meta:
        model = JobCard
        fields = [
            'id', 'job_number', 'status', 'priority', 'department',
            'customer', 'customer_name', 'customer_phone',
            'vehicle', 'vehicle_info',
            'service_type', 'customer_request', 'diagnosis', 'internal_notes',
            'estimated_hours', 'actual_hours',
            'estimated_completion', 'promised_date', 'actual_completion',
            'current_mileage_in', 'current_mileage_out',
            'fuel_level_in', 'fuel_level_out',
            'valuables_declaration',
            'customer_signature', 'customer_signed_at',
            'requires_inspection', 'inspection_type', 'inspection_completed',
            'requires_road_test', 'road_test_completed', 'road_test_notes',
            'is_warranty_work', 'warranty_reference', 'warranty_notes',
            'is_insurance_claim', 'insurance_company', 'insurance_claim_number', 'insurance_approved_amount',
            'service_lines', 'status_history',
            'assigned_technicians', 'current_bay',
            'quotes', 'inspections', 'time_entries_summary',
            'reception_by', 'reception_by_name',
            'advisor_by', 'advisor_by_name',
            'created_by', 'created_by_name',
            'checked_in_at', 'work_started_at', 'work_completed_at', 'delivered_at',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'job_number', 'created_by', 'created_at', 'updated_at']
    
    def get_vehicle_info(self, obj):
        vehicle = obj.vehicle
        return {
            'id': vehicle.id,
            'license_plate': vehicle.license_plate,
            'vin': vehicle.vin,
            'make': vehicle.make,
            'model': vehicle.model,
            'year': vehicle.year,
            'color': vehicle.color,
            'current_mileage': vehicle.current_mileage,
        }
    
    def get_assigned_technicians(self, obj):
        return [
            {'id': t.id, 'name': t.full_name, 'role': t.role}
            for t in obj.assigned_technicians.all()
        ]
    
    def get_current_bay(self, obj):
        assignment = obj.bay_assignments.filter(ended_at__isnull=True).first()
        if assignment:
            return {
                'id': assignment.bay.id,
                'name': assignment.bay.name,
                'started_at': assignment.started_at,
            }
        return None
    
    def get_quotes(self, obj):
        return [
            {
                'id': q.id,
                'quote_number': q.quote_number,
                'status': q.status,
                'total': str(q.total),
                'is_supplementary': q.is_supplementary,
            }
            for q in obj.quotes.all()
        ]
    
    def get_inspections(self, obj):
        return [
            {
                'id': i.id,
                'inspection_type': i.inspection_type,
                'status': i.status,
                'completed_at': i.completed_at,
            }
            for i in obj.inspections.all()
        ]
    
    def get_time_entries_summary(self, obj):
        entries = obj.time_entries.all()
        total_minutes = sum(e.duration_minutes or 0 for e in entries)
        return {
            'total_hours': round(total_minutes / 60, 2),
            'entry_count': entries.count(),
        }


class JobCardCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating job cards."""
    
    class Meta:
        model = JobCard
        fields = [
            'id',
            'customer', 'vehicle',
            'priority', 'service_type',
            'customer_request', 'diagnosis', 'internal_notes',
            'estimated_hours', 'estimated_completion', 'promised_date',
            'current_mileage_in', 'fuel_level_in',
            'valuables_declaration',
            'requires_inspection', 'inspection_type',
            'requires_road_test',
            'is_warranty_work', 'warranty_reference',
            'is_insurance_claim', 'insurance_company', 'insurance_claim_number',
        ]
        read_only_fields = ['id']
    
    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user
        validated_data['reception_by'] = self.context['request'].user
        return super().create(validated_data)


class JobCardUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating job cards."""
    
    class Meta:
        model = JobCard
        fields = [
            'priority', 'service_type',
            'customer_request', 'diagnosis', 'internal_notes',
            'estimated_hours', 'estimated_completion', 'promised_date',
            'current_mileage_out', 'fuel_level_out',
            'requires_road_test', 'road_test_notes',
            'is_warranty_work', 'warranty_reference', 'warranty_notes',
            'is_insurance_claim', 'insurance_company', 'insurance_claim_number', 'insurance_approved_amount',
        ]


class JobCardStatusUpdateSerializer(serializers.Serializer):
    """Serializer for updating job status."""
    status = serializers.ChoiceField(choices=JobCard.STATUS_CHOICES)
    reason = serializers.CharField(required=False, allow_blank=True)
    notes = serializers.CharField(required=False, allow_blank=True)


# ============================================================
# INSPECTION
# ============================================================

class InspectionItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = InspectionItem
        fields = [
            'id', 'category', 'name', 'name_ar', 'code',
            'description', 'sort_order', 'is_active'
        ]


class InspectionCategorySerializer(serializers.ModelSerializer):
    items = InspectionItemSerializer(many=True, read_only=True)
    
    class Meta:
        model = InspectionCategory
        fields = [
            'id', 'template', 'name', 'name_ar', 'code',
            'description', 'icon', 'sort_order', 'is_active',
            'items'
        ]


class InspectionTemplateSerializer(serializers.ModelSerializer):
    categories = InspectionCategorySerializer(many=True, read_only=True)
    item_count = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = InspectionTemplate
        fields = [
            'id', 'name', 'name_ar', 'code', 'description',
            'template_type', 'is_default', 'is_active',
            'categories', 'item_count',
            'created_at', 'updated_at'
        ]


class InspectionResultSerializer(serializers.ModelSerializer):
    item_name = serializers.CharField(source='item.name', read_only=True)
    
    class Meta:
        model = InspectionResult
        fields = [
            'id', 'inspection', 'item', 'item_name',
            'status', 'notes', 'requires_attention',
            'estimated_repair_cost', 'priority',
            'added_to_quote', 'marked_at'
        ]


class InspectionPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = InspectionPhoto
        fields = [
            'id', 'inspection', 'result', 'photo_url', 'thumbnail_url',
            'description', 'uploaded_at'
        ]


class InspectionSerializer(serializers.ModelSerializer):
    results = InspectionResultSerializer(many=True, read_only=True)
    photos = InspectionPhotoSerializer(many=True, read_only=True)
    template_name = serializers.CharField(source='template.name', read_only=True)
    inspector_name = serializers.CharField(source='inspector.full_name', read_only=True)
    
    class Meta:
        model = Inspection
        fields = [
            'id', 'job', 'template', 'template_name',
            'inspection_type', 'status',
            'inspector', 'inspector_name',
            'started_at', 'completed_at',
            'findings_summary', 'recommendations',
            'customer_informed', 'customer_informed_at',
            'results', 'photos',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class InspectionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Inspection
        fields = ['job', 'template', 'inspection_type']


# ============================================================
# QUOTES
# ============================================================

class QuoteItemSerializer(serializers.ModelSerializer):
    part = serializers.UUIDField(source='part_id', required=False, allow_null=True)
    part_name = serializers.CharField(source='part_name', read_only=True)
    line_total = serializers.SerializerMethodField()
    
    class Meta:
        model = QuoteItem
        fields = [
            'id', 'quote', 'item_type', 'sequence_order',
            'description', 'part', 'part_name', 'part_number',
            'quantity', 'unit', 'unit_cost', 'unit_price', 'total',
            'line_total', 'discount_percent', 'discount_amount',
            'is_approved', 'is_from_inspection', 'inspection_result',
            'technician_notes', 'created_at'
        ]
        read_only_fields = ['id', 'total', 'created_at']
    
    def get_line_total(self, obj):
        return str(obj.get_line_total())


class QuoteApprovalLogSerializer(serializers.ModelSerializer):
    action_by_name = serializers.CharField(source='action_by.full_name', read_only=True)
    
    class Meta:
        model = QuoteApprovalLog
        fields = [
            'id', 'quote', 'action', 'action_by', 'action_by_name',
            'action_at', 'notes', 'ip_address',
            'items_approved', 'items_rejected'
        ]


class QuoteListSerializer(serializers.ModelSerializer):
    job_number = serializers.CharField(source='job.job_number', read_only=True)
    customer_name = serializers.CharField(source='job.customer.display_name', read_only=True)
    
    class Meta:
        model = Quote
        fields = [
            'id', 'quote_number', 'job', 'job_number', 'customer_name',
            'status', 'revision_number', 'is_supplementary',
            'subtotal', 'tax_amount', 'discount_amount', 'total',
            'valid_until', 'created_at'
        ]


class QuoteDetailSerializer(serializers.ModelSerializer):
    job_number = serializers.CharField(source='job.job_number', read_only=True)
    customer_info = serializers.SerializerMethodField()
    vehicle_info = serializers.SerializerMethodField()
    items = QuoteItemSerializer(many=True, read_only=True)
    approval_logs = QuoteApprovalLogSerializer(many=True, read_only=True)
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.full_name', read_only=True)
    
    class Meta:
        model = Quote
        fields = [
            'id', 'quote_number', 'job', 'job_number',
            'customer_info', 'vehicle_info',
            'status', 'revision_number', 'is_supplementary', 'parent_quote',
            'subtotal', 'tax_rate', 'tax_amount',
            'discount_type', 'discount_value', 'discount_amount',
            'total',
            'valid_until', 'approval_token', 'approval_token_expires',
            'approved_at', 'approved_by', 'approved_by_name',
            'rejected_at', 'rejection_reason',
            'internal_notes', 'customer_notes',
            'items', 'approval_logs',
            'created_by', 'created_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'quote_number', 'approval_token', 'created_by', 'created_at', 'updated_at']
    
    def get_customer_info(self, obj):
        customer = obj.job.customer
        return {
            'id': customer.id,
            'name': customer.display_name,
            'phone': customer.phone,
            'email': customer.email,
        }
    
    def get_vehicle_info(self, obj):
        vehicle = obj.job.vehicle
        return {
            'id': vehicle.id,
            'license_plate': vehicle.license_plate,
            'make': vehicle.make,
            'model': vehicle.model,
            'year': vehicle.year,
        }


class QuoteCreateSerializer(serializers.ModelSerializer):
    items = QuoteItemSerializer(many=True, required=False)
    
    class Meta:
        model = Quote
        fields = [
            'id',
            'job', 'is_supplementary', 'parent_quote',
            'tax_rate', 'discount_type', 'discount_value',
            'valid_until', 'internal_notes', 'customer_notes',
            'items'
        ]
        read_only_fields = ['id']
    
    def create(self, validated_data):
        items_data = validated_data.pop('items', [])
        validated_data['created_by'] = self.context['request'].user
        quote = Quote.objects.create(**validated_data)
        
        for idx, item_data in enumerate(items_data):
            item_data['quote'] = quote
            item_data['sequence_order'] = idx + 1
            QuoteItem.objects.create(**item_data)
        
        quote.calculate_totals()
        return quote


class QuoteApprovalSerializer(serializers.Serializer):
    """Serializer for customer quote approval."""
    approved_items = serializers.ListField(
        child=serializers.UUIDField(),
        required=False
    )
    rejected_items = serializers.ListField(
        child=serializers.UUIDField(),
        required=False
    )
    notes = serializers.CharField(required=False, allow_blank=True)


# ============================================================
# JOB ASSIGNMENT & TIME TRACKING
# ============================================================

class JobAssignmentSerializer(serializers.ModelSerializer):
    technician_name = serializers.CharField(source='technician.full_name', read_only=True)
    job_number = serializers.CharField(source='job.job_number', read_only=True)
    
    class Meta:
        model = JobAssignment
        fields = [
            'id', 'job', 'job_number', 'technician', 'technician_name',
            'service_line', 'assigned_at', 'started_at', 'completed_at',
            'estimated_hours', 'actual_hours', 'status', 'notes',
            'assigned_by'
        ]
        read_only_fields = ['id', 'assigned_by', 'assigned_at']


class BayAssignmentSerializer(serializers.ModelSerializer):
    bay_name = serializers.CharField(source='bay.name', read_only=True)
    job_number = serializers.CharField(source='job.job_number', read_only=True)
    
    class Meta:
        model = BayAssignment
        fields = [
            'id', 'job', 'job_number', 'bay', 'bay_name',
            'started_at', 'ended_at', 'duration_minutes',
            'assigned_by', 'notes'
        ]
        read_only_fields = ['id', 'assigned_by', 'duration_minutes']


class TimeEntrySerializer(serializers.ModelSerializer):
    technician_name = serializers.CharField(source='technician.full_name', read_only=True)
    job_number = serializers.CharField(source='job.job_number', read_only=True)
    
    class Meta:
        model = TimeEntry
        fields = [
            'id', 'job', 'job_number', 'technician', 'technician_name',
            'service_line',
            'clock_in', 'clock_out', 'duration_minutes',
            'entry_type', 'is_billable', 'notes', 'created_at'
        ]
        read_only_fields = ['id', 'duration_minutes', 'created_at']


class TechnicianTimesheetSerializer(serializers.Serializer):
    """Serializer for technician daily timesheet."""
    technician_id = serializers.UUIDField()
    technician_name = serializers.CharField()
    date = serializers.DateField()
    entries = TimeEntrySerializer(many=True)
    total_hours = serializers.FloatField()
    billable_hours = serializers.FloatField()


# ============================================================
# QUALITY CONTROL
# ============================================================

class QCItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = QCItem
        fields = [
            'id', 'template', 'category', 'name', 'name_ar',
            'description', 'is_critical', 'sort_order', 'is_active'
        ]


class QCTemplateSerializer(serializers.ModelSerializer):
    items = QCItemSerializer(many=True, read_only=True)
    
    class Meta:
        model = QCTemplate
        fields = [
            'id', 'name', 'name_ar', 'description',
            'is_default', 'is_active', 'items',
            'created_at', 'updated_at'
        ]


class QCItemResultSerializer(serializers.ModelSerializer):
    item_name = serializers.CharField(source='item.name', read_only=True)
    
    class Meta:
        model = QCItemResult
        fields = [
            'id', 'qc_check', 'item', 'item_name',
            'status', 'notes', 'photo_url', 'checked_at'
        ]


class QCCheckSerializer(serializers.ModelSerializer):
    inspector_name = serializers.CharField(source='inspector.full_name', read_only=True)
    job_number = serializers.CharField(source='job.job_number', read_only=True)
    results = QCItemResultSerializer(many=True, read_only=True)
    
    class Meta:
        model = QCCheck
        fields = [
            'id', 'job', 'job_number', 'template',
            'inspector', 'inspector_name',
            'status', 'round_number',
            'started_at', 'completed_at',
            'overall_notes', 'failure_reason',
            'road_test_required', 'road_test_completed',
            'road_test_notes', 'road_test_mileage',
            'results', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class DeliveryChecklistSerializer(serializers.ModelSerializer):
    completed_by_name = serializers.CharField(source='completed_by.full_name', read_only=True)
    
    class Meta:
        model = DeliveryChecklist
        fields = [
            'id', 'job', 'vehicle_washed', 'interior_cleaned',
            'keys_returned', 'documents_returned', 'valuables_returned',
            'customer_walkthrough', 'customer_satisfied',
            'customer_signature', 'customer_feedback',
            'photos_taken', 'completion_notes',
            'completed_by', 'completed_by_name', 'completed_at'
        ]
        read_only_fields = ['id', 'completed_at']


# ============================================================
# APPOINTMENTS
# ============================================================

class TimeSlotSerializer(serializers.ModelSerializer):
    class Meta:
        model = TimeSlot
        fields = [
            'id', 'day_of_week', 'start_time', 'end_time',
            'slot_duration_minutes', 'max_appointments',
            'is_active'
        ]


class AppointmentSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.display_name', read_only=True)
    vehicle_info = serializers.SerializerMethodField()
    
    class Meta:
        model = Appointment
        fields = [
            'id', 'customer', 'customer_name',
            'vehicle', 'vehicle_info',
            'service_type', 'description',
            'appointment_date', 'appointment_time', 'estimated_duration_hours',
            'status', 'reminder_sent', 'confirmed_at',
            'notes', 'created_by', 'created_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at']
    
    def get_vehicle_info(self, obj):
        if obj.vehicle:
            return {
                'id': obj.vehicle.id,
                'license_plate': obj.vehicle.license_plate,
                'make': obj.vehicle.make,
                'model': obj.vehicle.model,
            }
        return None


# ============================================================
# GANTT CHART DATA
# ============================================================

class GanttJobSerializer(serializers.Serializer):
    """Serializer for jobs in Gantt chart."""
    id = serializers.UUIDField()
    job_number = serializers.CharField()
    title = serializers.CharField()
    customer_name = serializers.CharField()
    vehicle_info = serializers.CharField()
    status = serializers.CharField()
    priority = serializers.CharField()
    estimated_hours = serializers.FloatField()
    start_time = serializers.DateTimeField()
    end_time = serializers.DateTimeField()
    bay_id = serializers.UUIDField(allow_null=True)
    technician_ids = serializers.ListField(child=serializers.UUIDField())


class GanttTechnicianSerializer(serializers.Serializer):
    """Serializer for technicians in Gantt chart."""
    id = serializers.UUIDField()
    name = serializers.CharField()
    role = serializers.CharField()
    skill_level = serializers.CharField()
    assignments = serializers.ListField(child=serializers.DictField())


class GanttDataSerializer(serializers.Serializer):
    """Combined Gantt chart data."""
    date = serializers.DateField()
    bays = BayAvailabilitySerializer(many=True)
    technicians = GanttTechnicianSerializer(many=True)
    pending_jobs = GanttJobSerializer(many=True)
    active_jobs = GanttJobSerializer(many=True)


# ============================================================
# CUSTOMER SATISFACTION SURVEY
# ============================================================

class QuickCSSurveySerializer(serializers.ModelSerializer):
    """Serializer for customer satisfaction surveys."""
    job_number = serializers.CharField(source='job.job_number', read_only=True)
    customer_name = serializers.CharField(source='job.customer.display_name', read_only=True)
    overall_score = serializers.SerializerMethodField()
    is_satisfied = serializers.SerializerMethodField()
    
    class Meta:
        model = QuickCSSurvey
        fields = [
            'id', 'job', 'job_number', 'customer_name',
            'q1_advisor_satisfaction', 'q2_requests_completed',
            'q3_wait_time_acceptable', 'q4_promise_time_met',
            'q5_explanation_clear', 'customer_comment',
            'submitted_via', 'submitted_at',
            'overall_score', 'is_satisfied',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'submitted_at', 'created_at', 'updated_at', 'job_number', 'customer_name']
    
    def get_overall_score(self, obj):
        return obj.overall_score()
    
    def get_is_satisfied(self, obj):
        return obj.is_satisfied()


# ============================================================
# PRODUCTION GROUPS & OBJECTIVES (Large/Enterprise Tiers)
# ============================================================

class GroupMembershipSerializer(serializers.ModelSerializer):
    """Serializer for group membership."""
    technician_name = serializers.CharField(source='technician.get_full_name', read_only=True)
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    
    class Meta:
        model = GroupMembership
        fields = [
            'id', 'group', 'technician', 'technician_name',
            'role', 'role_display',
            'pay_rate', 'override_rate',
            'joined_at', 'left_at', 'is_active'
        ]
        read_only_fields = ['id', 'joined_at', 'technician_name', 'role_display']


class ProductionGroupSerializer(serializers.ModelSerializer):
    """Serializer for production groups."""
    group_type_display = serializers.CharField(source='get_group_type_display', read_only=True)
    group_leader_name = serializers.CharField(source='group_leader.get_full_name', read_only=True, allow_null=True)
    lead_technician_name = serializers.CharField(source='lead_technician.get_full_name', read_only=True, allow_null=True)
    member_count = serializers.SerializerMethodField()
    can_add_member = serializers.SerializerMethodField()
    members = GroupMembershipSerializer(source='memberships', many=True, read_only=True)
    assigned_bay_names = serializers.SerializerMethodField()
    
    class Meta:
        model = ProductionGroup
        fields = [
            'id', 'name', 'code', 'description',
            'group_type', 'group_type_display',
            'group_leader', 'group_leader_name',
            'lead_technician', 'lead_technician_name',
            'production_unit_leader', 'senior_advisor', 'junior_advisor',
            'assigned_bays', 'assigned_bay_names',
            'max_technicians', 'member_count', 'can_add_member',
            'is_active', 'members',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'group_type_display', 'group_leader_name', 'lead_technician_name',
            'member_count', 'can_add_member', 'members', 'assigned_bay_names',
            'created_at', 'updated_at'
        ]
    
    def get_member_count(self, obj):
        return obj.get_member_count()
    
    def get_can_add_member(self, obj):
        return obj.can_add_member()
    
    def get_assigned_bay_names(self, obj):
        return [bay.name for bay in obj.assigned_bays.all()]


class ProductionObjectiveSerializer(serializers.ModelSerializer):
    """Serializer for production objectives."""
    technician_name = serializers.CharField(source='technician.get_full_name', read_only=True)
    group_name = serializers.CharField(source='group.name', read_only=True, allow_null=True)
    period_type_display = serializers.CharField(source='get_period_type_display', read_only=True)
    productivity_status = serializers.SerializerMethodField()
    
    class Meta:
        model = ProductionObjective
        fields = [
            'id', 'technician', 'technician_name', 'group', 'group_name',
            'period_type', 'period_type_display', 'period_date',
            'target_frh', 'target_units', 'target_revenue',
            'actual_frh', 'actual_units', 'actual_revenue',
            'productivity_percentage', 'is_met', 'productivity_status',
            'consecutive_misses', 'call_in_triggered', 'call_in_date', 'call_in_notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'technician_name', 'group_name', 'period_type_display',
            'productivity_percentage', 'is_met', 'productivity_status',
            'created_at', 'updated_at'
        ]
    
    def get_productivity_status(self, obj):
        """Get status indicator based on productivity."""
        if obj.productivity_percentage is None:
            return 'pending'
        elif obj.productivity_percentage >= 100:
            return 'met'
        elif obj.productivity_percentage >= 75:
            return 'on_track'
        elif obj.productivity_percentage >= 50:
            return 'at_risk'
        else:
            return 'behind'
