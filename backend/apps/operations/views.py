"""
Operations Views - Phase 2
Core job card, quote, inspection, QC, assignment, Gantt views
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db.models import Sum, Count, Q
from datetime import timedelta, datetime
import secrets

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
from .serializers import (
    ServiceCategorySerializer, ServiceTypeSerializer,
    BayTypeSerializer, BaySerializer, BayAvailabilitySerializer,
    JobCardListSerializer, JobCardDetailSerializer,
    JobCardCreateSerializer, JobCardUpdateSerializer, JobCardStatusUpdateSerializer,
    JobServiceLineSerializer, JobStatusHistorySerializer,
    InspectionTemplateSerializer, InspectionSerializer, InspectionCreateSerializer,
    InspectionResultSerializer, InspectionPhotoSerializer,
    QuoteListSerializer, QuoteDetailSerializer, QuoteCreateSerializer,
    QuoteItemSerializer, QuoteApprovalSerializer, QuoteApprovalLogSerializer,
    JobAssignmentSerializer, BayAssignmentSerializer, TimeEntrySerializer,
    TechnicianTimesheetSerializer,
    QCTemplateSerializer, QCCheckSerializer, QCItemResultSerializer, DeliveryChecklistSerializer,
    TimeSlotSerializer, AppointmentSerializer,
    GanttDataSerializer, GanttJobSerializer,
)


# ============================================================
# SERVICE CATEGORIES & TYPES
# ============================================================

class ServiceCategoryViewSet(viewsets.ModelViewSet):
    """ViewSet for Service Categories."""
    queryset = ServiceCategory.objects.filter(is_active=True).order_by('sequence_order')
    serializer_class = ServiceCategorySerializer
    permission_classes = [IsAuthenticated]
    search_fields = ['name', 'code']


class ServiceTypeViewSet(viewsets.ModelViewSet):
    """ViewSet for Service Types."""
    queryset = ServiceType.objects.filter(is_active=True).order_by('sequence_order')
    serializer_class = ServiceTypeSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    search_fields = ['name', 'code']
    filterset_fields = ['category', 'skill_required']


# ============================================================
# BAY MANAGEMENT
# ============================================================

class BayTypeViewSet(viewsets.ModelViewSet):
    """ViewSet for Bay Types."""
    queryset = BayType.objects.filter(is_active=True)
    serializer_class = BayTypeSerializer
    permission_classes = [IsAuthenticated]


class BayViewSet(viewsets.ModelViewSet):
    """ViewSet for Bay Management."""
    queryset = Bay.objects.filter(is_active=True).order_by('sequence_order')
    serializer_class = BaySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['bay_type', 'current_status', 'is_operational']
    
    @action(detail=True, methods=['post'])
    def set_status(self, request, pk=None):
        """Update bay status."""
        bay = self.get_object()
        new_status = request.data.get('status')
        
        if new_status not in ['available', 'occupied', 'reserved', 'maintenance']:
            return Response(
                {'error': 'Invalid status.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        bay.current_status = new_status
        
        if new_status == 'maintenance':
            bay.is_operational = False
            bay.out_of_service_reason = request.data.get('reason', 'Under maintenance')
        elif new_status == 'available':
            bay.is_operational = True
            bay.out_of_service_reason = ''
            bay.current_job = None
        
        bay.save()
        
        return Response(BaySerializer(bay).data)
    
    @action(detail=False, methods=['get'])
    def availability(self, request):
        """Get bay availability for Gantt chart."""
        date_str = request.query_params.get('date', timezone.now().date().isoformat())
        
        try:
            target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            target_date = timezone.now().date()
        
        bays = Bay.objects.filter(is_active=True, is_operational=True).order_by('sequence_order')
        
        result = []
        for bay in bays:
            assignments = BayAssignment.objects.filter(
                bay=bay,
                started_at__date=target_date
            ).select_related('job')
            
            result.append({
                'id': bay.id,
                'name': bay.name,
                'bay_type': bay.bay_type.name if bay.bay_type else 'General',
                'color': bay.bay_type.color if bay.bay_type else '#6B7280',
                'assignments': [
                    {
                        'job_id': a.job.id,
                        'job_number': a.job.job_number,
                        'start': a.started_at.isoformat(),
                        'end': a.ended_at.isoformat() if a.ended_at else None,
                    }
                    for a in assignments
                ]
            })
        
        return Response(result)


# ============================================================
# JOB CARD
# ============================================================

class JobCardViewSet(viewsets.ModelViewSet):
    """ViewSet for Job Card management - the core of workshop operations."""
    queryset = JobCard.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['job_number', 'customer__first_name', 'customer__last_name', 
                     'vehicle__license_plate', 'vehicle__vin']
    ordering_fields = ['created_at', 'priority', 'status', 'promised_date']
    ordering = ['-created_at']
    filterset_fields = ['status', 'priority', 'department', 'service_type']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return JobCardListSerializer
        elif self.action == 'create':
            return JobCardCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return JobCardUpdateSerializer
        return JobCardDetailSerializer
    
    def get_queryset(self):
        queryset = JobCard.objects.select_related(
            'customer', 'vehicle', 'reception_by', 'advisor_by'
        ).prefetch_related('assigned_technicians', 'service_lines')
        
        # Filter by department
        department = self.request.query_params.get('department')
        if department:
            queryset = queryset.filter(department=department)
        
        # Filter active only
        if self.request.query_params.get('active_only') == 'true':
            queryset = queryset.exclude(status__in=['delivered', 'cancelled'])
        
        return queryset
    
    def perform_create(self, serializer):
        job = serializer.save()
        # Create initial status history
        JobStatusHistory.objects.create(
            job=job,
            from_status='',
            to_status='pending',
            changed_by=self.request.user,
            notes='Job created'
        )
    
    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        """Update job status with history tracking."""
        job = self.get_object()
        serializer = JobCardStatusUpdateSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        old_status = job.status
        new_status = serializer.validated_data['status']
        
        # Validate status transition
        valid_transitions = self._get_valid_transitions(old_status)
        if new_status not in valid_transitions:
            return Response(
                {'error': f'Cannot transition from {old_status} to {new_status}.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update job
        job.status = new_status
        
        # Update timestamps based on status
        now = timezone.now()
        if new_status == 'checked_in':
            job.checked_in_at = now
            job.department = 'receipt'
        elif new_status == 'in_progress':
            job.work_started_at = now
            job.department = 'workshop'
        elif new_status == 'work_completed':
            job.work_completed_at = now
        elif new_status == 'quality_check':
            job.department = 'qc'
        elif new_status == 'delivered':
            job.delivered_at = now
            job.actual_completion = now
        
        job.save()
        
        # Record history
        JobStatusHistory.objects.create(
            job=job,
            from_status=old_status,
            to_status=new_status,
            changed_by=request.user,
            reason=serializer.validated_data.get('reason', ''),
            notes=serializer.validated_data.get('notes', '')
        )
        
        return Response(JobCardDetailSerializer(job).data)
    
    def _get_valid_transitions(self, current_status):
        """Define valid status transitions."""
        transitions = {
            'pending': ['checked_in', 'cancelled'],
            'checked_in': ['pre_inspection', 'quote_sent', 'cancelled'],
            'pre_inspection': ['quote_sent', 'cancelled'],
            'quote_sent': ['waiting_approval', 'cancelled'],
            'waiting_approval': ['approved', 'cancelled'],
            'approved': ['parts_ordering', 'in_progress'],
            'parts_ordering': ['waiting_parts', 'in_progress'],
            'waiting_parts': ['in_progress', 'on_hold'],
            'in_progress': ['work_completed', 'on_hold', 'waiting_parts'],
            'on_hold': ['in_progress', 'cancelled'],
            'work_completed': ['quality_check'],
            'quality_check': ['ready', 'in_progress'],  # Can go back if failed
            'ready': ['delivered'],
            'delivered': [],
            'cancelled': [],
        }
        return transitions.get(current_status, [])
    
    @action(detail=True, methods=['post'])
    def assign_technician(self, request, pk=None):
        """Assign technician(s) to job."""
        job = self.get_object()
        technician_ids = request.data.get('technician_ids', [])
        service_line_id = request.data.get('service_line_id')
        estimated_hours = request.data.get('estimated_hours')
        
        from apps.users.models import User
        
        assignments = []
        for tech_id in technician_ids:
            try:
                technician = User.objects.get(id=tech_id)
                assignment, created = JobAssignment.objects.get_or_create(
                    job=job,
                    technician=technician,
                    service_line_id=service_line_id,
                    defaults={
                        'assigned_by': request.user,
                        'estimated_hours': estimated_hours,
                    }
                )
                assignments.append(assignment)
                
                # Add to job's assigned technicians
                job.assigned_technicians.add(technician)
                
            except User.DoesNotExist:
                pass
        
        return Response({
            'status': 'success',
            'assignments': JobAssignmentSerializer(assignments, many=True).data
        })
    
    @action(detail=True, methods=['post'])
    def assign_bay(self, request, pk=None):
        """Assign job to a bay."""
        job = self.get_object()
        bay_id = request.data.get('bay_id')
        
        try:
            bay = Bay.objects.get(id=bay_id)
        except Bay.DoesNotExist:
            return Response(
                {'error': 'Bay not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if bay.current_status != 'available':
            return Response(
                {'error': 'Bay is not available.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # End any existing bay assignment for this job
        BayAssignment.objects.filter(job=job, ended_at__isnull=True).update(
            ended_at=timezone.now()
        )
        
        # Create new assignment
        assignment = BayAssignment.objects.create(
            job=job,
            bay=bay,
            assigned_by=request.user,
            started_at=timezone.now()
        )
        
        # Update bay status
        bay.current_status = 'occupied'
        bay.current_job = job
        bay.save()
        
        return Response(BayAssignmentSerializer(assignment).data)
    
    @action(detail=True, methods=['post'])
    def release_bay(self, request, pk=None):
        """Release job from bay."""
        job = self.get_object()
        
        # Find active bay assignment
        assignment = BayAssignment.objects.filter(
            job=job, 
            ended_at__isnull=True
        ).first()
        
        if not assignment:
            return Response(
                {'error': 'Job is not assigned to any bay.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # End assignment
        assignment.ended_at = timezone.now()
        assignment.save()
        
        # Release bay
        bay = assignment.bay
        bay.current_status = 'available'
        bay.current_job = None
        bay.save()
        
        return Response({'status': 'success', 'message': 'Bay released.'})
    
    @action(detail=True, methods=['post'])
    def clock_in(self, request, pk=None):
        """Clock in time for a technician on this job."""
        job = self.get_object()
        technician_id = request.data.get('technician_id', request.user.id)
        service_line_id = request.data.get('service_line_id')
        
        # Check for existing open entry
        open_entry = TimeEntry.objects.filter(
            job=job,
            technician_id=technician_id,
            clock_out__isnull=True
        ).first()
        
        if open_entry:
            return Response(
                {'error': 'Already clocked in on this job.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        entry = TimeEntry.objects.create(
            job=job,
            technician_id=technician_id,
            service_line_id=service_line_id,
            clock_in=timezone.now(),
            entry_type=request.data.get('entry_type', 'work'),
            is_billable=request.data.get('is_billable', True),
        )
        
        return Response(TimeEntrySerializer(entry).data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['post'])
    def clock_out(self, request, pk=None):
        """Clock out time for a technician on this job."""
        job = self.get_object()
        technician_id = request.data.get('technician_id', request.user.id)
        
        entry = TimeEntry.objects.filter(
            job=job,
            technician_id=technician_id,
            clock_out__isnull=True
        ).first()
        
        if not entry:
            return Response(
                {'error': 'No open time entry found.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        entry.clock_out = timezone.now()
        entry.notes = request.data.get('notes', '')
        entry.save()
        
        return Response(TimeEntrySerializer(entry).data)
    
    @action(detail=True, methods=['get'])
    def time_entries(self, request, pk=None):
        """Get all time entries for a job."""
        job = self.get_object()
        entries = job.time_entries.all().order_by('-clock_in')
        return Response(TimeEntrySerializer(entries, many=True).data)
    
    @action(detail=True, methods=['post'])
    def add_service_line(self, request, pk=None):
        """Add a service line to job."""
        job = self.get_object()
        serializer = JobServiceLineSerializer(data={
            **request.data,
            'job': job.id
        })
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class JobServiceLineViewSet(viewsets.ModelViewSet):
    """ViewSet for Job Service Lines."""
    queryset = JobServiceLine.objects.all()
    serializer_class = JobServiceLineSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['job', 'status', 'assigned_technician']


# ============================================================
# INSPECTION
# ============================================================

class InspectionTemplateViewSet(viewsets.ModelViewSet):
    """ViewSet for Inspection Templates (36-point, 360-point, custom)."""
    queryset = InspectionTemplate.objects.filter(is_active=True)
    serializer_class = InspectionTemplateSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def defaults(self, request):
        """Get default templates (36-point and 360-point)."""
        templates = InspectionTemplate.objects.filter(
            is_default=True, is_active=True
        )
        return Response(InspectionTemplateSerializer(templates, many=True).data)


class InspectionViewSet(viewsets.ModelViewSet):
    """ViewSet for Inspections."""
    queryset = Inspection.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['job', 'status', 'inspection_type']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return InspectionCreateSerializer
        return InspectionSerializer
    
    def perform_create(self, serializer):
        inspection = serializer.save(
            inspector=self.request.user,
            started_at=timezone.now()
        )
        
        # Pre-populate results from template
        if inspection.template:
            for category in inspection.template.categories.all():
                for item in category.items.filter(is_active=True):
                    InspectionResult.objects.create(
                        inspection=inspection,
                        item=item,
                        status='not_checked'
                    )
    
    @action(detail=True, methods=['post'])
    def update_result(self, request, pk=None):
        """Update a single inspection result."""
        inspection = self.get_object()
        item_id = request.data.get('item_id')
        result_status = request.data.get('status')
        notes = request.data.get('notes', '')
        requires_attention = request.data.get('requires_attention', False)
        estimated_cost = request.data.get('estimated_repair_cost')
        priority = request.data.get('priority', 'medium')
        
        try:
            result = InspectionResult.objects.get(
                inspection=inspection,
                item_id=item_id
            )
            result.status = result_status
            result.notes = notes
            result.requires_attention = requires_attention
            if estimated_cost:
                result.estimated_repair_cost = estimated_cost
            result.priority = priority
            result.marked_at = timezone.now()
            result.save()
            
            return Response(InspectionResultSerializer(result).data)
        except InspectionResult.DoesNotExist:
            return Response(
                {'error': 'Result not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Complete an inspection."""
        inspection = self.get_object()
        
        inspection.status = 'completed'
        inspection.completed_at = timezone.now()
        inspection.findings_summary = request.data.get('findings_summary', '')
        inspection.recommendations = request.data.get('recommendations', '')
        inspection.save()
        
        # Update job inspection status
        job = inspection.job
        job.inspection_completed = True
        job.save()
        
        return Response(InspectionSerializer(inspection).data)
    
    @action(detail=True, methods=['post'])
    def generate_quote_items(self, request, pk=None):
        """Generate quote items from inspection findings."""
        inspection = self.get_object()
        
        results_needing_attention = inspection.results.filter(
            requires_attention=True,
            added_to_quote=False
        )
        
        quote = Quote.objects.filter(job=inspection.job, status='draft').first()
        if not quote:
            quote = Quote.objects.create(
                job=inspection.job,
                created_by=request.user
            )
        
        items_created = []
        for result in results_needing_attention:
            item = QuoteItem.objects.create(
                quote=quote,
                item_type='labor',
                description=f"{result.item.name}: {result.notes}",
                quantity=1,
                unit_price=result.estimated_repair_cost or 0,
                is_from_inspection=True,
                inspection_result=result
            )
            items_created.append(item)
            result.added_to_quote = True
            result.save()
        
        quote.calculate_totals()
        
        return Response({
            'quote_id': quote.id,
            'items_created': len(items_created)
        })


# ============================================================
# QUOTES
# ============================================================

class QuoteViewSet(viewsets.ModelViewSet):
    """ViewSet for Quotes."""
    queryset = Quote.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    ordering_fields = ['created_at', 'total']
    ordering = ['-created_at']
    filterset_fields = ['job', 'status', 'is_supplementary']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return QuoteListSerializer
        elif self.action == 'create':
            return QuoteCreateSerializer
        return QuoteDetailSerializer
    
    def get_queryset(self):
        return Quote.objects.select_related('job', 'job__customer', 'job__vehicle')
    
    @action(detail=True, methods=['post'])
    def send_to_customer(self, request, pk=None):
        """Send quote to customer for approval."""
        quote = self.get_object()
        
        if quote.status != 'draft':
            return Response(
                {'error': 'Only draft quotes can be sent.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Generate approval token
        quote.approval_token = secrets.token_urlsafe(32)
        quote.approval_token_expires = timezone.now() + timedelta(days=7)
        quote.status = 'sent'
        quote.save()
        
        # TODO: Send notification (WhatsApp/SMS) with approval link
        
        return Response({
            'status': 'success',
            'message': 'Quote sent to customer.',
            'approval_link': f'/quote-approval/{quote.approval_token}'
        })
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve quote (internal or by customer token)."""
        quote = self.get_object()
        serializer = QuoteApprovalSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        approved_items = serializer.validated_data.get('approved_items', [])
        rejected_items = serializer.validated_data.get('rejected_items', [])
        
        # If specific items provided, mark partial approval
        if approved_items or rejected_items:
            for item_id in approved_items:
                QuoteItem.objects.filter(id=item_id, quote=quote).update(is_approved=True)
            for item_id in rejected_items:
                QuoteItem.objects.filter(id=item_id, quote=quote).update(is_approved=False)
            
            # Check if any items approved
            has_approved = quote.items.filter(is_approved=True).exists()
            quote.status = 'partially_approved' if has_approved and rejected_items else 'approved'
        else:
            # Full approval
            quote.items.update(is_approved=True)
            quote.status = 'approved'
        
        quote.approved_at = timezone.now()
        quote.approved_by = request.user
        quote.save()
        
        # Log approval
        QuoteApprovalLog.objects.create(
            quote=quote,
            action='approved' if quote.status == 'approved' else 'partially_approved',
            action_by=request.user,
            notes=serializer.validated_data.get('notes', ''),
            items_approved=list(approved_items),
            items_rejected=list(rejected_items)
        )
        
        # Update job status
        job = quote.job
        if job.status == 'waiting_approval':
            job.status = 'approved'
            job.save()
        
        return Response(QuoteDetailSerializer(quote).data)
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """Reject quote."""
        quote = self.get_object()
        reason = request.data.get('reason', '')
        
        quote.status = 'rejected'
        quote.rejected_at = timezone.now()
        quote.rejection_reason = reason
        quote.save()
        
        QuoteApprovalLog.objects.create(
            quote=quote,
            action='rejected',
            action_by=request.user,
            notes=reason
        )
        
        return Response({'status': 'success', 'message': 'Quote rejected.'})
    
    @action(detail=True, methods=['post'])
    def create_revision(self, request, pk=None):
        """Create a revision of the quote."""
        original_quote = self.get_object()
        
        # Create new quote
        new_quote = Quote.objects.create(
            job=original_quote.job,
            parent_quote=original_quote,
            revision_number=original_quote.revision_number + 1,
            is_supplementary=original_quote.is_supplementary,
            tax_rate=original_quote.tax_rate,
            created_by=request.user
        )
        
        # Copy items
        for item in original_quote.items.all():
            QuoteItem.objects.create(
                quote=new_quote,
                item_type=item.item_type,
                description=item.description,
                part=item.part,
                part_number=item.part_number,
                quantity=item.quantity,
                unit=item.unit,
                unit_cost=item.unit_cost,
                unit_price=item.unit_price,
                sequence_order=item.sequence_order
            )
        
        new_quote.calculate_totals()
        
        return Response(QuoteDetailSerializer(new_quote).data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['post'])
    def add_item(self, request, pk=None):
        """Add item to quote."""
        quote = self.get_object()
        
        serializer = QuoteItemSerializer(data={
            **request.data,
            'quote': quote.id
        })
        
        if serializer.is_valid():
            serializer.save()
            quote.calculate_totals()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class QuoteItemViewSet(viewsets.ModelViewSet):
    """ViewSet for Quote Items."""
    queryset = QuoteItem.objects.all()
    serializer_class = QuoteItemSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['quote', 'item_type', 'is_approved']
    
    def perform_update(self, serializer):
        item = serializer.save()
        item.quote.calculate_totals()
    
    def perform_destroy(self, instance):
        quote = instance.quote
        instance.delete()
        quote.calculate_totals()


# ============================================================
# QUALITY CONTROL
# ============================================================

class QCTemplateViewSet(viewsets.ModelViewSet):
    """ViewSet for QC Templates."""
    queryset = QCTemplate.objects.filter(is_active=True)
    serializer_class = QCTemplateSerializer
    permission_classes = [IsAuthenticated]


class QCCheckViewSet(viewsets.ModelViewSet):
    """ViewSet for QC Checks."""
    queryset = QCCheck.objects.all()
    serializer_class = QCCheckSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['job', 'status']
    
    def perform_create(self, serializer):
        qc = serializer.save(
            inspector=self.request.user,
            started_at=timezone.now()
        )
        
        # Pre-populate items from template
        if qc.template:
            for item in qc.template.items.filter(is_active=True):
                QCItemResult.objects.create(
                    qc_check=qc,
                    item=item,
                    status='pending'
                )
    
    @action(detail=True, methods=['post'])
    def update_item(self, request, pk=None):
        """Update a QC item result."""
        qc = self.get_object()
        item_id = request.data.get('item_id')
        result_status = request.data.get('status')
        notes = request.data.get('notes', '')
        
        try:
            result = QCItemResult.objects.get(qc_check=qc, item_id=item_id)
            result.status = result_status
            result.notes = notes
            result.photo_url = request.data.get('photo_url', '')
            result.checked_at = timezone.now()
            result.save()
            
            return Response(QCItemResultSerializer(result).data)
        except QCItemResult.DoesNotExist:
            return Response(
                {'error': 'Item not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Complete QC check."""
        qc = self.get_object()
        
        # Check if any critical items failed
        failed_critical = qc.results.filter(
            item__is_critical=True,
            status='fail'
        ).exists()
        
        if failed_critical:
            qc.status = 'failed'
            qc.failure_reason = request.data.get('failure_reason', 'Critical items failed.')
        else:
            # Check if any non-critical failed
            any_failed = qc.results.filter(status='fail').exists()
            qc.status = 'failed' if any_failed else 'passed'
            if any_failed:
                qc.failure_reason = request.data.get('failure_reason', 'Some items failed.')
        
        qc.completed_at = timezone.now()
        qc.overall_notes = request.data.get('notes', '')
        qc.save()
        
        # Update job status
        job = qc.job
        if qc.status == 'passed':
            job.status = 'ready'
        else:
            job.status = 'in_progress'  # Send back to workshop
        job.save()
        
        return Response(QCCheckSerializer(qc).data)


class DeliveryChecklistViewSet(viewsets.ModelViewSet):
    """ViewSet for Delivery Checklists."""
    queryset = DeliveryChecklist.objects.all()
    serializer_class = DeliveryChecklistSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['job']
    
    def perform_create(self, serializer):
        checklist = serializer.save(
            completed_by=self.request.user,
            completed_at=timezone.now()
        )
        
        # Update job as delivered
        job = checklist.job
        job.status = 'delivered'
        job.delivered_at = timezone.now()
        job.save()


# ============================================================
# TIME TRACKING & ASSIGNMENTS
# ============================================================

class TimeEntryViewSet(viewsets.ModelViewSet):
    """ViewSet for Time Entries."""
    queryset = TimeEntry.objects.all()
    serializer_class = TimeEntrySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['job', 'technician', 'entry_type', 'is_billable']
    ordering = ['-clock_in']
    
    @action(detail=False, methods=['get'])
    def my_timesheet(self, request):
        """Get current user's timesheet for today."""
        today = timezone.now().date()
        entries = TimeEntry.objects.filter(
            technician=request.user,
            clock_in__date=today
        ).order_by('-clock_in')
        
        total_minutes = sum(e.duration_minutes or 0 for e in entries)
        
        return Response({
            'date': today.isoformat(),
            'entries': TimeEntrySerializer(entries, many=True).data,
            'total_hours': round(total_minutes / 60, 2)
        })
    
    @action(detail=False, methods=['get'])
    def technician_timesheet(self, request):
        """Get timesheet for a technician on a specific date."""
        technician_id = request.query_params.get('technician_id')
        date_str = request.query_params.get('date', timezone.now().date().isoformat())
        
        try:
            target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            target_date = timezone.now().date()
        
        entries = TimeEntry.objects.filter(
            technician_id=technician_id,
            clock_in__date=target_date
        ).order_by('-clock_in')
        
        total_minutes = sum(e.duration_minutes or 0 for e in entries)
        billable_minutes = sum(
            e.duration_minutes or 0 for e in entries if e.is_billable
        )
        
        return Response({
            'date': target_date.isoformat(),
            'entries': TimeEntrySerializer(entries, many=True).data,
            'total_hours': round(total_minutes / 60, 2),
            'billable_hours': round(billable_minutes / 60, 2)
        })


class JobAssignmentViewSet(viewsets.ModelViewSet):
    """ViewSet for Job Assignments."""
    queryset = JobAssignment.objects.all()
    serializer_class = JobAssignmentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['job', 'technician', 'status']
    
    def perform_create(self, serializer):
        serializer.save(assigned_by=self.request.user)
    
    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        """Start working on assignment."""
        assignment = self.get_object()
        assignment.status = 'in_progress'
        assignment.started_at = timezone.now()
        assignment.save()
        return Response(JobAssignmentSerializer(assignment).data)
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Complete assignment."""
        assignment = self.get_object()
        assignment.status = 'completed'
        assignment.completed_at = timezone.now()
        assignment.save()
        return Response(JobAssignmentSerializer(assignment).data)


class BayAssignmentViewSet(viewsets.ModelViewSet):
    """ViewSet for Bay Assignments."""
    queryset = BayAssignment.objects.all()
    serializer_class = BayAssignmentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['job', 'bay']
    
    def perform_create(self, serializer):
        serializer.save(assigned_by=self.request.user)


# ============================================================
# APPOINTMENTS
# ============================================================

class TimeSlotViewSet(viewsets.ModelViewSet):
    """ViewSet for Time Slots."""
    queryset = TimeSlot.objects.filter(is_active=True)
    serializer_class = TimeSlotSerializer
    permission_classes = [IsAuthenticated]


class AppointmentViewSet(viewsets.ModelViewSet):
    """ViewSet for Appointments."""
    queryset = Appointment.objects.all()
    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['customer', 'vehicle', 'status', 'appointment_date']
    ordering = ['appointment_date', 'appointment_time']
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    @action(detail=True, methods=['post'])
    def confirm(self, request, pk=None):
        """Confirm appointment."""
        appointment = self.get_object()
        appointment.status = 'confirmed'
        appointment.confirmed_at = timezone.now()
        appointment.save()
        return Response(AppointmentSerializer(appointment).data)
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel appointment."""
        appointment = self.get_object()
        appointment.status = 'cancelled'
        appointment.notes = request.data.get('reason', '')
        appointment.save()
        return Response({'status': 'success'})
    
    @action(detail=True, methods=['post'])
    def convert_to_job(self, request, pk=None):
        """Convert appointment to job card."""
        appointment = self.get_object()
        
        job = JobCard.objects.create(
            customer=appointment.customer,
            vehicle=appointment.vehicle,
            service_type=appointment.service_type,
            customer_request=appointment.description,
            estimated_hours=appointment.estimated_duration_hours,
            created_by=request.user,
            reception_by=request.user
        )
        
        appointment.status = 'completed'
        appointment.save()
        
        return Response({
            'status': 'success',
            'job_id': job.id,
            'job_number': job.job_number
        })


# ============================================================
# GANTT DASHBOARD
# ============================================================

class GanttDashboardView(APIView):
    """API endpoint for Gantt dashboard data."""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get all data for Gantt dashboard."""
        date_str = request.query_params.get('date', timezone.now().date().isoformat())
        
        try:
            target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            target_date = timezone.now().date()
        
        # Get bays with assignments
        bays = Bay.objects.filter(is_active=True, is_operational=True).order_by('sequence_order')
        bays_data = []
        
        for bay in bays:
            assignments = BayAssignment.objects.filter(
                bay=bay,
                started_at__date=target_date
            ).select_related('job', 'job__customer', 'job__vehicle')
            
            bays_data.append({
                'id': str(bay.id),
                'name': bay.name,
                'bay_type': bay.bay_type.name if bay.bay_type else 'General',
                'color': bay.bay_type.color if bay.bay_type else '#6B7280',
                'assignments': [
                    {
                        'job_id': str(a.job.id),
                        'job_number': a.job.job_number,
                        'customer': a.job.customer.display_name,
                        'vehicle': f"{a.job.vehicle.make} {a.job.vehicle.model}",
                        'license_plate': a.job.vehicle.license_plate,
                        'start': a.started_at.isoformat(),
                        'end': a.ended_at.isoformat() if a.ended_at else None,
                        'status': a.job.status,
                    }
                    for a in assignments
                ]
            })
        
        # Get technicians with assignments
        from apps.users.models import User
        technicians = User.objects.filter(
            role__in=['technician', 'engineer'],
            is_active=True
        )
        
        techs_data = []
        for tech in technicians:
            assignments = JobAssignment.objects.filter(
                technician=tech,
                assigned_at__date=target_date
            ).select_related('job')
            
            techs_data.append({
                'id': str(tech.id),
                'name': tech.full_name,
                'role': tech.role,
                'skill_level': tech.skill_level,
                'assignments': [
                    {
                        'job_id': str(a.job.id),
                        'job_number': a.job.job_number,
                        'start': a.started_at.isoformat() if a.started_at else a.assigned_at.isoformat(),
                        'end': a.completed_at.isoformat() if a.completed_at else None,
                        'estimated_hours': float(a.estimated_hours) if a.estimated_hours else None,
                        'status': a.status,
                    }
                    for a in assignments
                ]
            })
        
        # Get pending jobs (not assigned)
        pending_jobs = JobCard.objects.filter(
            status__in=['approved', 'parts_ordering'],
            bay_assignments__isnull=True
        ).distinct()[:20]
        
        pending_data = [
            {
                'id': str(job.id),
                'job_number': job.job_number,
                'title': job.service_type or job.customer_request[:50] if job.customer_request else 'No description',
                'customer_name': job.customer.display_name,
                'vehicle_info': f"{job.vehicle.make} {job.vehicle.model}",
                'status': job.status,
                'priority': job.priority,
                'estimated_hours': float(job.estimated_hours) if job.estimated_hours else 1,
            }
            for job in pending_jobs
        ]
        
        # Get active jobs for today
        active_jobs = JobCard.objects.filter(
            status='in_progress',
            updated_at__date=target_date
        )[:30]
        
        active_data = [
            {
                'id': str(job.id),
                'job_number': job.job_number,
                'title': job.service_type or job.customer_request[:50] if job.customer_request else 'No description',
                'customer_name': job.customer.display_name,
                'vehicle_info': f"{job.vehicle.make} {job.vehicle.model}",
                'status': job.status,
                'priority': job.priority,
                'estimated_hours': float(job.estimated_hours) if job.estimated_hours else 1,
            }
            for job in active_jobs
        ]
        
        return Response({
            'date': target_date.isoformat(),
            'bays': bays_data,
            'technicians': techs_data,
            'pending_jobs': pending_data,
            'active_jobs': active_data,
        })


class DashboardKPIView(APIView):
    """API endpoint for dashboard KPIs."""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get dashboard KPIs."""
        today = timezone.now().date()
        
        # Job counts
        jobs_today = JobCard.objects.filter(created_at__date=today).count()
        jobs_in_progress = JobCard.objects.filter(status='in_progress').count()
        jobs_pending_approval = JobCard.objects.filter(status='waiting_approval').count()
        jobs_ready = JobCard.objects.filter(status='ready').count()
        
        # Bay utilization
        total_bays = Bay.objects.filter(is_active=True, is_operational=True).count()
        occupied_bays = Bay.objects.filter(current_status='occupied').count()
        bay_utilization = round((occupied_bays / total_bays * 100) if total_bays > 0 else 0, 1)
        
        # Quotes
        pending_quotes = Quote.objects.filter(status='sent').count()
        approved_today = Quote.objects.filter(approved_at__date=today).count()
        
        # Appointments
        appointments_today = Appointment.objects.filter(
            appointment_date=today,
            status__in=['pending', 'confirmed']
        ).count()
        
        return Response({
            'jobs': {
                'today': jobs_today,
                'in_progress': jobs_in_progress,
                'pending_approval': jobs_pending_approval,
                'ready': jobs_ready,
            },
            'bays': {
                'total': total_bays,
                'occupied': occupied_bays,
                'utilization_percent': bay_utilization,
            },
            'quotes': {
                'pending': pending_quotes,
                'approved_today': approved_today,
            },
            'appointments': {
                'today': appointments_today,
            }
        })
