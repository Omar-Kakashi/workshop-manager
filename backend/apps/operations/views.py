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
from django.conf import settings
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
    QuickCSSurvey,
    ProductionGroup, GroupMembership, ProductionObjective,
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
    QuickCSSurveySerializer,
    ProductionGroupSerializer, GroupMembershipSerializer, ProductionObjectiveSerializer,
)


# ============================================================
# SERVICE CATEGORIES & TYPES
# ============================================================

class ServiceCategoryViewSet(viewsets.ModelViewSet):
    """ViewSet for Service Categories."""
    queryset = ServiceCategory.objects.filter(is_active=True).order_by('sort_order')
    serializer_class = ServiceCategorySerializer
    permission_classes = [IsAuthenticated]
    search_fields = ['name', 'code']


class ServiceTypeViewSet(viewsets.ModelViewSet):
    """ViewSet for Service Types."""
    queryset = ServiceType.objects.filter(is_active=True).order_by('sort_order')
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
    queryset = Bay.objects.filter(is_active=True).order_by('sort_order')
    serializer_class = BaySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['bay_type', 'current_status', 'out_of_service']
    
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
            bay.out_of_service = True
            bay.out_of_service_reason = request.data.get('reason', 'Under maintenance')
        elif new_status == 'available':
            bay.out_of_service = False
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
        
        bays = Bay.objects.filter(is_active=True, out_of_service=False).order_by('sort_order')
        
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
    
    @action(detail=False, methods=['get'])
    def capacity(self, request):
        """Calculate bay capacity and utilization."""
        # Get date range
        days = int(request.query_params.get('days', 7))
        start_date = timezone.now().date()
        
        bays = Bay.objects.filter(is_active=True, out_of_service=False)
        total_capacity = bays.count() * 8 * days  # 8 hours per day
        
        # Calculate used capacity from bay assignments
        from django.db.models import Sum, F
        assignments = BayAssignment.objects.filter(
            started_at__date__gte=start_date,
            started_at__date__lt=start_date + timedelta(days=days)
        )
        
        total_used_hours = 0
        for assignment in assignments:
            if assignment.ended_at:
                duration = (assignment.ended_at - assignment.started_at).total_seconds() / 3600
                total_used_hours += duration
        
        utilization_percent = round((total_used_hours / total_capacity * 100) if total_capacity > 0 else 0, 1)
        
        return Response({
            'total_bays': bays.count(),
            'total_capacity_hours': total_capacity,
            'used_capacity_hours': round(total_used_hours, 1),
            'utilization_percent': utilization_percent,
            'available_capacity_hours': round(total_capacity - total_used_hours, 1),
            'period_days': days
        })
    
    @action(detail=True, methods=['post'])
    def reserve(self, request, pk=None):
        """Reserve bay for specific time period."""
        bay = self.get_object()
        
        if bay.out_of_service:
            return Response(
                {'error': 'Bay is out of service.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if bay is already occupied or reserved
        active_assignments = BayAssignment.objects.filter(
            bay=bay,
            ended_at__isnull=True
        )
        
        if active_assignments.exists():
            return Response(
                {'error': 'Bay is currently occupied.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        bay.current_status = 'reserved'
        bay.save()
        
        return Response({
            'status': 'success',
            'message': f'Bay {bay.name} reserved.',
            'bay': BaySerializer(bay).data
        })
    
    @action(detail=True, methods=['post'])
    def release_reservation(self, request, pk=None):
        """Release bay reservation."""
        bay = self.get_object()
        
        if bay.current_status != 'reserved':
            return Response(
                {'error': 'Bay is not reserved.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        bay.current_status = 'available'
        bay.save()
        
        return Response({
            'status': 'success',
            'message': f'Bay {bay.name} reservation released.'
        })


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
    filterset_fields = ['status', 'priority', 'department', 'service_category']
    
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
            'customer', 'vehicle', 'reception_by', 'advisor'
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
        elif new_status == 'on_hold':
            job.on_hold_at = now
            job.on_hold_reason = serializer.validated_data.get('reason', '') or serializer.validated_data.get('notes', '')
        elif new_status == 'cancelled':
            job.cancelled_at = now
            job.cancelled_by = request.user
            job.cancelled_reason = serializer.validated_data.get('reason', '') or serializer.validated_data.get('notes', '')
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
        start_time = request.data.get('start_time')
        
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
        
        # Parse start_time if provided, otherwise use current time
        if start_time:
            from django.utils.dateparse import parse_datetime
            parsed_time = parse_datetime(start_time)
            assignment_start = parsed_time if parsed_time else timezone.now()
        else:
            assignment_start = timezone.now()
        
        # Create new assignment
        assignment = BayAssignment.objects.create(
            job=job,
            bay=bay,
            assigned_by=request.user,
            started_at=assignment_start
        )

        job.assigned_bay = bay
        job.save(update_fields=['assigned_bay'])
        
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

        job.assigned_bay = None
        job.save(update_fields=['assigned_bay'])
        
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
    
    @action(detail=True, methods=['post'])
    def checkin(self, request, pk=None):
        """Complete vehicle check-in process."""
        job = self.get_object()
        
        if job.status != 'pending':
            return Response(
                {'error': 'Job must be in pending status for check-in.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update job with check-in details
        job.customer_complaint = request.data.get('customer_complaint', '')
        job.check_in_mileage = request.data.get('mileage')
        job.fuel_level = request.data.get('fuel_level')
        job.valuables = request.data.get('valuables', '')
        job.customer_signature_url = request.data.get('signature_url', '')
        job.checked_in_at = timezone.now()
        job.reception_by = request.user
        
        # Update status
        old_status = job.status
        job.status = 'checked_in'
        job.save()
        
        # Record status history
        JobStatusHistory.objects.create(
            job=job,
            from_status=old_status,
            to_status='checked_in',
            changed_by=request.user,
            notes='Vehicle checked in'
        )
        
        # Handle damage markers if provided
        from apps.vehicles.models import DamageMarker
        damage_markers = request.data.get('damage_markers', [])
        for marker_data in damage_markers:
            DamageMarker.objects.create(
                vehicle=job.vehicle,
                job_card=job,
                view_name=marker_data.get('view_name'),
                x_percent=marker_data.get('x_percent'),
                y_percent=marker_data.get('y_percent'),
                damage_type=marker_data.get('damage_type'),
                severity=marker_data.get('severity', 'minor'),
                description=marker_data.get('description', ''),
                photo_url=marker_data.get('photo_url', ''),
                added_by=request.user
            )
        
        return Response(JobCardDetailSerializer(job).data)
    
    @action(detail=True, methods=['post'])
    def start_inspection(self, request, pk=None):
        """Start pre-inspection for job."""
        job = self.get_object()
        
        if job.status not in ['checked_in', 'pending']:
            return Response(
                {'error': 'Job must be checked in to start inspection.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        template_id = request.data.get('template_id')
        inspection_type = request.data.get('inspection_type', 'quick_check')
        
        # Get or create default template if not provided
        if not template_id:
            if inspection_type == '360_point':
                template = InspectionTemplate.objects.filter(
                    is_default=True, name__icontains='360'
                ).first()
            else:
                template = InspectionTemplate.objects.filter(
                    is_default=True, name__icontains='36'
                ).first()
        else:
            template = InspectionTemplate.objects.filter(id=template_id).first()
        
        # Create inspection
        inspection = Inspection.objects.create(
            job=job,
            template=template,
            inspection_type=inspection_type,
            inspector=request.user,
            status='in_progress',
            started_at=timezone.now()
        )
        
        # Pre-populate results from template
        if template:
            for category in template.categories.all():
                for item in category.items.filter(is_active=True):
                    InspectionResult.objects.create(
                        inspection=inspection,
                        item=item,
                        status='not_checked'
                    )
        
        # Update job status
        old_status = job.status
        job.status = 'pre_inspection'
        job.save()
        
        JobStatusHistory.objects.create(
            job=job,
            from_status=old_status,
            to_status='pre_inspection',
            changed_by=request.user,
            notes='Pre-inspection started'
        )
        
        from .serializers import InspectionSerializer
        return Response(InspectionSerializer(inspection).data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['get'])
    def print_pdf(self, request, pk=None):
        """Generate and return job card PDF."""
        from django.http import HttpResponse
        from core.prints.job_card_pdf import generate_job_card_pdf
        
        job = self.get_object()
        
        # Prepare job data for PDF
        job_data = {
            'job_number': job.job_number,
            'status': job.get_status_display(),
            'priority': job.priority,
            'created_at': job.created_at,
            'promised_date': job.promised_date,
            'customer': {
                'name': job.customer.display_name,
                'phone': job.customer.phone,
                'email': job.customer.email,
            },
            'vehicle': {
                'make': job.vehicle.make,
                'model': job.vehicle.model,
                'year': job.vehicle.year,
                'license_plate': job.vehicle.plate_number,
                'vin': job.vehicle.vin,
                'mileage': job.check_in_mileage,
            },
            'complaint': job.customer_complaint,
            'diagnosis': job.diagnosis,
            'service_lines': [
                {
                    'type': line.line_type,
                    'description': line.description,
                    'quantity': line.quantity,
                    'unit_price': line.unit_price,
                    'total': line.total,
                    'status': line.status,
                }
                for line in job.service_lines.all()
            ],
            'assigned_technicians': [
                tech.get_full_name() for tech in job.assigned_technicians.all()
            ],
            'assigned_bay': job.assigned_bay.name if job.assigned_bay else None,
            'notes': job.internal_notes,
        }
        
        # Generate PDF
        pdf_bytes = generate_job_card_pdf(job_data)
        
        # Return as download
        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = f'inline; filename="job_card_{job.job_number}.pdf"'
        return response
    
    @action(detail=True, methods=['patch'])
    def update_service_line(self, request, pk=None):
        """Update an existing service line."""
        job = self.get_object()
        line_id = request.data.get('line_id')
        
        if not line_id:
            return Response(
                {'error': 'line_id is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            line = JobServiceLine.objects.get(id=line_id, job=job)
        except JobServiceLine.DoesNotExist:
            return Response(
                {'error': 'Service line not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Update fields
        updatable_fields = [
            'description', 'line_type', 'category', 'quantity',
            'unit_price', 'discount_percent', 'tax_rate',
            'estimated_hours', 'assigned_technician', 'notes'
        ]
        
        for field in updatable_fields:
            if field in request.data:
                setattr(line, field, request.data[field])
        
        line.save()
        
        # Log in status history
        job.status_history.append({
            'status': job.status,
            'timestamp': timezone.now().isoformat(),
            'user': request.user.get_full_name(),
            'notes': f'Service line updated: {line.description[:50]}'
        })
        job.save(update_fields=['status_history'])
        
        return Response(JobServiceLineSerializer(line).data)
    
    @action(detail=True, methods=['delete'])
    def remove_service_line(self, request, pk=None):
        """Remove a service line from job."""
        job = self.get_object()
        line_id = request.data.get('line_id')
        
        if not line_id:
            return Response(
                {'error': 'line_id is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            line = JobServiceLine.objects.get(id=line_id, job=job)
            description = line.description
            line.delete()
            
            # Log in status history
            job.status_history.append({
                'status': job.status,
                'timestamp': timezone.now().isoformat(),
                'user': request.user.get_full_name(),
                'notes': f'Service line removed: {description[:50]}'
            })
            job.save(update_fields=['status_history'])
            
            return Response({'status': 'success', 'message': 'Service line removed.'})
        except JobServiceLine.DoesNotExist:
            return Response(
                {'error': 'Service line not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=True, methods=['post'])
    def request_parts(self, request, pk=None):
        """Request parts for job - transitions to waiting_parts status."""
        job = self.get_object()
        
        # Valid states where parts can be requested
        valid_statuses = ['approved', 'in_progress', 'on_hold']
        if job.status not in valid_statuses:
            return Response(
                {'error': f'Cannot request parts from status: {job.status}. Must be approved, in_progress, or on_hold.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        parts_list = request.data.get('parts', [])
        if not parts_list:
            return Response(
                {'error': 'Parts list is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        notes = request.data.get('notes', '')
        
        # Store previous status for resumption
        previous_status = job.status
        
        # Update job status
        job.status = 'waiting_parts'
        job.parts_request = {
            'parts': parts_list,
            'requested_by': request.user.get_full_name(),
            'requested_at': timezone.now().isoformat(),
            'notes': notes,
            'previous_status': previous_status
        }
        
        # Log in status history
        job.status_history.append({
            'status': 'waiting_parts',
            'timestamp': timezone.now().isoformat(),
            'user': request.user.get_full_name(),
            'notes': f'Parts requested: {len(parts_list)} items. {notes}'
        })
        
        job.save()
        
        return Response({
            'status': 'success',
            'message': 'Parts request submitted.',
            'job_status': job.status,
            'parts_count': len(parts_list)
        })
    
    @action(detail=True, methods=['post'])
    def put_on_hold(self, request, pk=None):
        """Put job on hold with reason."""
        job = self.get_object()
        
        # Cannot hold if already in terminal state
        terminal_statuses = ['delivered', 'cancelled']
        if job.status in terminal_statuses:
            return Response(
                {'error': f'Cannot put on hold: job is {job.status}.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if job.status == 'on_hold':
            return Response(
                {'error': 'Job is already on hold.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        reason = request.data.get('reason', '')
        if not reason:
            return Response(
                {'error': 'Reason is required for putting job on hold.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Store previous status for resumption
        previous_status = job.status
        
        job.status = 'on_hold'
        job.hold_reason = reason
        job.held_at = timezone.now()
        job.held_by = request.user
        
        # Store hold info in status history
        job.status_history.append({
            'status': 'on_hold',
            'timestamp': timezone.now().isoformat(),
            'user': request.user.get_full_name(),
            'notes': f'Held: {reason}',
            'previous_status': previous_status
        })
        
        job.save()
        
        return Response({
            'status': 'success',
            'message': 'Job put on hold.',
            'reason': reason,
            'held_at': job.held_at
        })
    
    @action(detail=True, methods=['post'])
    def resume_job(self, request, pk=None):
        """Resume job from on_hold status."""
        job = self.get_object()
        
        if job.status != 'on_hold':
            return Response(
                {'error': 'Job is not on hold.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Find previous status from history
        previous_status = 'approved'  # default
        for history_entry in reversed(job.status_history):
            if history_entry.get('previous_status'):
                previous_status = history_entry['previous_status']
                break
        
        notes = request.data.get('notes', '')
        
        job.status = previous_status
        job.hold_reason = None
        job.held_at = None
        job.held_by = None
        
        # Log resume in status history
        job.status_history.append({
            'status': previous_status,
            'timestamp': timezone.now().isoformat(),
            'user': request.user.get_full_name(),
            'notes': f'Resumed from hold. {notes}'
        })
        
        job.save()
        
        return Response({
            'status': 'success',
            'message': 'Job resumed.',
            'new_status': job.status
        })
    
    @action(detail=True, methods=['get'])
    def parts_needed(self, request, pk=None):
        """Get list of parts needed for this job (from service lines and inspection)."""
        job = self.get_object()
        
        parts_needed = []
        
        # Parts from service lines
        for line in job.service_lines.all():
            if hasattr(line, 'part') and line.part:
                parts_needed.append({
                    'source': 'service_line',
                    'part_id': line.part.id,
                    'part_number': line.part.part_number,
                    'part_name': line.part.name,
                    'quantity': line.quantity or 1,
                    'unit_price': line.part.selling_price,
                    'total': (line.quantity or 1) * line.part.selling_price
                })
        
        # Parts from parts_request JSONField (if any)
        if job.parts_request:
            for requested_part in job.parts_request.get('parts', []):
                parts_needed.append({
                    'source': 'requested',
                    **requested_part
                })
        
        return Response({
            'job_number': job.job_number,
            'total_parts': len(parts_needed),
            'parts': parts_needed,
            'status': job.status
        })
    
    @action(detail=True, methods=['post'])
    def reserve_parts(self, request, pk=None):
        """Reserve parts from inventory for this job."""
        from apps.inventory.models import Part, Stock
        
        job = self.get_object()
        parts_to_reserve = request.data.get('parts', [])
        warehouse_id = request.data.get('warehouse_id')
        
        if not parts_to_reserve:
            return Response(
                {'error': 'parts array is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if not warehouse_id:
            return Response(
                {'error': 'warehouse_id is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        reservations = []
        errors = []
        
        for part_data in parts_to_reserve:
            part_id = part_data.get('part_id')
            quantity = Decimal(str(part_data.get('quantity', 0)))
            
            try:
                part = Part.objects.get(id=part_id)
                stock = Stock.objects.get(part=part, warehouse_id=warehouse_id)
                
                # Check availability
                if quantity > stock.available_quantity:
                    errors.append({
                        'part': part.part_number,
                        'error': f'Insufficient stock. Available: {stock.available_quantity}'
                    })
                    continue
                
                # Reserve
                stock.quantity_reserved += quantity
                stock.save()
                
                reservations.append({
                    'part_number': part.part_number,
                    'quantity': quantity,
                    'reserved': True
                })
                
            except (Part.DoesNotExist, Stock.DoesNotExist) as e:
                errors.append({
                    'part_id': part_id,
                    'error': str(e)
                })
        
        # Log in job history
        job.status_history.append({
            'status': job.status,
            'timestamp': timezone.now().isoformat(),
            'user': request.user.get_full_name(),
            'notes': f'Reserved {len(reservations)} parts from inventory'
        })
        job.save(update_fields=['status_history'])
        
        return Response({
            'status': 'success',
            'reserved': len(reservations),
            'reservations': reservations,
            'errors': errors
        })
    
    @action(detail=True, methods=['post'])
    def issue_reserved_parts(self, request, pk=None):
        """Issue previously reserved parts to the job."""
        from apps.inventory.models import Part, Stock, StockMovement
        from apps.inventory.models import Warehouse
        
        job = self.get_object()
        warehouse_id = request.data.get('warehouse_id')
        
        if not warehouse_id:
            return Response(
                {'error': 'warehouse_id is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        parts_to_issue = request.data.get('parts', [])
        
        if not parts_to_issue:
            return Response(
                {'error': 'parts array is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        issued = []
        errors = []
        
        try:
            warehouse = Warehouse.objects.get(id=warehouse_id)
        except Warehouse.DoesNotExist:
            return Response(
                {'error': 'Warehouse not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        for part_data in parts_to_issue:
            part_id = part_data.get('part_id')
            quantity = Decimal(str(part_data.get('quantity', 0)))
            
            try:
                part = Part.objects.get(id=part_id)
                stock = Stock.objects.get(part=part, warehouse=warehouse)
                
                # Check if sufficient stock
                if quantity > stock.quantity_on_hand:
                    errors.append({
                        'part': part.part_number,
                        'error': f'Insufficient stock. On hand: {stock.quantity_on_hand}'
                    })
                    continue
                
                # Create stock movement (issue)
                movement = StockMovement.objects.create(
                    part=part,
                    warehouse=warehouse,
                    movement_type='issue',
                    quantity=-quantity,
                    unit_cost=part.cost_price,
                    reference_number=job.job_number,
                    job=job,
                    performed_by=request.user,
                    notes=f"Issued to job {job.job_number}"
                )
                
                # Update stock
                stock.quantity_on_hand -= quantity
                if stock.quantity_reserved >= quantity:
                    stock.quantity_reserved -= quantity
                stock.save()
                
                movement.balance_after = stock.quantity_on_hand
                movement.save()
                
                issued.append({
                    'part_number': part.part_number,
                    'quantity': quantity,
                    'movement_id': movement.id
                })
                
            except (Part.DoesNotExist, Stock.DoesNotExist) as e:
                errors.append({
                    'part_id': part_id,
                    'error': str(e)
                })
        
        # Log in job history
        job.status_history.append({
            'status': job.status,
            'timestamp': timezone.now().isoformat(),
            'user': request.user.get_full_name(),
            'notes': f'Issued {len(issued)} parts to job'
        })
        job.save(update_fields=['status_history'])
        
        return Response({
            'status': 'success',
            'issued': len(issued),
            'parts': issued,
            'errors': errors
        })
    
    @action(detail=True, methods=['post'])
    def cancel_job(self, request, pk=None):
        """Cancel job with reason (terminal action)."""
        job = self.get_object()
        
        # Cannot cancel if already delivered or cancelled
        if job.status in ['delivered', 'cancelled']:
            return Response(
                {'error': f'Cannot cancel: job is already {job.status}.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        reason = request.data.get('reason', '')
        if not reason:
            return Response(
                {'error': 'Cancellation reason is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        job.status = 'cancelled'
        job.cancellation_reason = reason
        job.cancelled_at = timezone.now()
        job.cancelled_by = request.user
        
        # Log cancellation in status history
        job.status_history.append({
            'status': 'cancelled',
            'timestamp': timezone.now().isoformat(),
            'user': request.user.get_full_name(),
            'notes': f'Cancelled: {reason}'
        })
        
        job.save()
        
        # Release assigned bay if any
        if job.assigned_bay:
            job.assigned_bay = None
            job.save(update_fields=['assigned_bay'])
        
        # Cancel any active time entries
        TimeEntry.objects.filter(
            job=job,
            clock_out__isnull=True
        ).update(
            clock_out=timezone.now(),
            notes='Auto-closed due to job cancellation'
        )
        
        return Response({
            'status': 'success',
            'message': 'Job cancelled.',
            'reason': reason,
            'cancelled_at': job.cancelled_at
        })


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
    
    @action(detail=True, methods=['post'])
    def batch_update_results(self, request, pk=None):
        """Batch update multiple inspection results at once."""
        inspection = self.get_object()
        results_data = request.data.get('results', [])
        
        if not results_data:
            return Response(
                {'error': 'results array is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        updated_count = 0
        errors = []
        
        for result_update in results_data:
            item_id = result_update.get('item_id')
            if not item_id:
                errors.append({'error': 'item_id missing in one of the results'})
                continue
            
            try:
                result = InspectionResult.objects.get(
                    inspection=inspection,
                    item_id=item_id
                )
                
                # Update fields if provided
                if 'status' in result_update:
                    result.status = result_update['status']
                if 'notes' in result_update:
                    result.notes = result_update['notes']
                if 'requires_attention' in result_update:
                    result.requires_attention = result_update['requires_attention']
                if 'estimated_repair_cost' in result_update:
                    result.estimated_repair_cost = result_update['estimated_repair_cost']
                if 'priority' in result_update:
                    result.priority = result_update['priority']
                
                result.marked_at = timezone.now()
                result.save()
                updated_count += 1
                
            except InspectionResult.DoesNotExist:
                errors.append({'item_id': item_id, 'error': 'Result not found'})
        
        return Response({
            'status': 'success',
            'updated_count': updated_count,
            'errors': errors
        })
    
    @action(detail=True, methods=['post'])
    def upload_photo(self, request, pk=None):
        """Upload photo for a specific inspection checkpoint."""
        inspection = self.get_object()
        item_id = request.data.get('item_id')
        photo = request.FILES.get('photo')
        
        if not item_id:
            return Response(
                {'error': 'item_id is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if not photo:
            return Response(
                {'error': 'photo file is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            result = InspectionResult.objects.get(
                inspection=inspection,
                item_id=item_id
            )
            
            # Save photo (assuming the model has photo field or JSONField for multiple photos)
            # For now, store in a photos JSONField as array of URLs
            if not result.photos:
                result.photos = []
            
            # Save the file (in production, this would go to S3/MinIO)
            from django.core.files.storage import default_storage
            file_name = f"inspections/{inspection.id}/{item_id}/{photo.name}"
            saved_path = default_storage.save(file_name, photo)
            photo_url = default_storage.url(saved_path)
            
            result.photos.append(photo_url)
            result.save()
            
            return Response({
                'status': 'success',
                'photo_url': photo_url,
                'total_photos': len(result.photos)
            })
            
        except InspectionResult.DoesNotExist:
            return Response(
                {'error': 'Inspection result not found.'},
                status=status.HTTP_404_NOT_FOUND
            )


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
        quote.sent_at = timezone.now()
        quote.status = 'sent'
        quote.save()
        
        # Send notification
        from apps.notifications.services import send_quote_notification
        
        method = request.data.get('method')  # Override customer preference if provided
        language = request.data.get('language', 'en')
        
        try:
            notification_result = send_quote_notification(quote, method=method, language=language)
        except Exception as e:
            # Log error but don't fail the request
            print(f"Failed to send notification for quote {quote.quote_number}: {e}")
            notification_result = {'status': 'failed', 'error': str(e)}
        
        return Response({
            'status': 'success',
            'message': 'Quote sent to customer.',
            'approval_link': f'/quote-approval/{quote.approval_token}',
            'notification': notification_result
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
                    part_id=item.part_id,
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
    
    @action(detail=True, methods=['post'], permission_classes=[])
    def mark_viewed(self, request, pk=None):
        """Mark quote as viewed by customer (public endpoint)."""
        quote = self.get_object()
        token = request.data.get('token')
        
        # Validate token if provided (for public access)
        if token and str(quote.approval_token) != token:
            return Response({'error': 'Invalid token.'}, status=status.HTTP_403_FORBIDDEN)
        
        if not quote.viewed_at:
            quote.status = 'viewed'
            quote.viewed_at = timezone.now()
            quote.save()
            
            # Log action
            QuoteApprovalLog.objects.create(
                quote=quote,
                action='viewed',
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT'),
                created_by=request.user if request.user.is_authenticated else None
            )
        
        return Response({'status': 'success', 'viewed_at': quote.viewed_at})
    
    @action(detail=False, methods=['post'])
    def create_supplementary(self, request):
        """Create supplementary quote for additional work discovered during service."""
        job_id = request.data.get('job_id')
        original_quote_id = request.data.get('original_quote_id')
        reason = request.data.get('reason', '')
        
        if not job_id:
            return Response({'error': 'job_id is required.'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            job = JobCard.objects.get(id=job_id)
        except JobCard.DoesNotExist:
            return Response({'error': 'Job not found.'}, status=status.HTTP_404_NOT_FOUND)
        
        # Create supplementary quote
        quote = Quote.objects.create(
            job=job,
            is_supplementary=True,
            supplementary_reason=reason,
            parent_quote_id=original_quote_id,
            status='draft',
            created_by=request.user
        )
        
        # Put job on hold until supplementary is approved
        if job.status not in ['on_hold', 'cancelled', 'delivered']:
            job.status = 'on_hold'
            job.on_hold_reason = f'Awaiting approval for supplementary quote: {reason}'
            job.on_hold_at = timezone.now()
            job.save()
        
        return Response(QuoteDetailSerializer(quote).data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['post'])
    def extend_validity(self, request, pk=None):
        """Extend quote validity period."""
        quote = self.get_object()
        days = int(request.data.get('days', 7))
        
        if days < 1 or days > 30:
            return Response(
                {'error': 'Days must be between 1 and 30.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        quote.valid_until = timezone.now() + timedelta(days=days)
        quote.save()
        
        return Response({
            'status': 'success',
            'valid_until': quote.valid_until,
            'message': f'Quote validity extended by {days} days.'
        })
    
    @action(detail=True, methods=['post'])
    def resend(self, request, pk=None):
        """Resend quote to customer with new token."""
        quote = self.get_object()
        
        if quote.status in ['approved', 'rejected', 'expired']:
            return Response(
                {'error': f'Cannot resend {quote.status} quote.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Regenerate token and expiry
        quote.approval_token = secrets.token_urlsafe(32)
        quote.approval_token_expires = timezone.now() + timedelta(days=7)
        quote.sent_at = timezone.now()
        quote.status = 'sent'
        quote.save()
        
        # Send notification
        from apps.notifications.services import send_quote_notification
        
        method = request.data.get('method')
        language = request.data.get('language', 'en')
        
        try:
            notification_result = send_quote_notification(quote, method=method, language=language)
        except Exception as e:
            print(f"Failed to send notification for quote {quote.quote_number}: {e}")
            notification_result = {'status': 'failed', 'error': str(e)}
        
        return Response({
            'status': 'success',
            'message': 'Quote resent to customer.',
            'approval_link': f'/quote-approval/{quote.approval_token}',
            'expires_at': quote.approval_token_expires,
            'notification': notification_result
        })
    
    @action(detail=False, methods=['post'], permission_classes=[])
    def public_approve(self, request):
        """Public endpoint for customer quote approval via token."""
        token = request.data.get('token')
        approved_items = request.data.get('approved_items', [])
        rejected_items = request.data.get('rejected_items', [])
        customer_notes = request.data.get('customer_notes', '')
        
        if not token:
            return Response({'error': 'Token is required.'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            quote = Quote.objects.get(approval_token=token)
        except Quote.DoesNotExist:
            return Response({'error': 'Invalid token.'}, status=status.HTTP_404_NOT_FOUND)
        
        # Check token expiry
        if quote.approval_token_expires and quote.approval_token_expires < timezone.now():
            quote.status = 'expired'
            quote.save()
            return Response(
                {'error': 'Quote approval link has expired.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if quote can be approved
        if quote.status not in ['sent', 'viewed']:
            return Response(
                {'error': f'Quote is already {quote.status}.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Process approval
        if approved_items or rejected_items:
            # Partial approval
            for item_id in approved_items:
                QuoteItem.objects.filter(id=item_id, quote=quote).update(is_approved=True)
            for item_id in rejected_items:
                QuoteItem.objects.filter(id=item_id, quote=quote).update(is_approved=False)
            
            has_approved = quote.items.filter(is_approved=True).exists()
            quote.status = 'partially_approved' if has_approved and rejected_items else 'approved'
        else:
            # Full approval
            quote.items.update(is_approved=True)
            quote.status = 'approved'
        
        quote.approved_at = timezone.now()
        quote.approved_by_customer = True
        quote.customer_notes = customer_notes
        quote.save()
        
        # Log approval
        QuoteApprovalLog.objects.create(
            quote=quote,
            action=quote.status,
            items_approved=list(approved_items) if approved_items else [],
            items_rejected=list(rejected_items) if rejected_items else [],
            notes=customer_notes,
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT')
        )
        
        # Update job status
        job = quote.job
        if job.status == 'waiting_approval':
            job.status = 'approved'
            job.save()
        
        # Trigger async tasks
        from .tasks import notify_quote_approved
        notify_quote_approved.delay(quote.id)
        
        # Auto-create invoice if finance integration enabled
        if getattr(settings, 'AUTO_CREATE_INVOICE_FROM_QUOTE', True):
            try:
                from apps.finance.services import create_invoice_from_quote
                invoice = create_invoice_from_quote(quote)
            except ImportError:
                # Finance module not fully implemented yet
                pass
            except Exception as e:
                print(f"Failed to create invoice for quote {quote.quote_number}: {e}")
        
        return Response({
            'status': 'success',
            'message': 'Quote approved successfully.',
            'quote': {
                'quote_number': quote.quote_number,
                'status': quote.status,
                'total': str(quote.total)
            }
        })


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
        qc.road_test_completed = request.data.get('road_test_completed', False)
        qc.road_test_notes = request.data.get('road_test_notes', '')
        qc.save()
        
        # Update job status
        job = qc.job
        old_status = job.status
        if qc.status == 'passed':
            job.status = 'ready'
            notes = 'QC passed - vehicle ready for delivery'
        else:
            job.status = 'in_progress'  # Send back to workshop
            notes = f'QC failed - {qc.failure_reason}'
        
        job.save()
        
        # Record status history
        JobStatusHistory.objects.create(
            job=job,
            from_status=old_status,
            to_status=job.status,
            changed_by=request.user,
            notes=notes
        )
        
        return Response(QCCheckSerializer(qc).data)
    
    @action(detail=True, methods=['post'])
    def start_road_test(self, request, pk=None):
        """Start road test for QC."""
        qc = self.get_object()
        
        qc.road_test_started_at = timezone.now()
        qc.road_test_notes = request.data.get('initial_notes', '')
        qc.save()
        
        return Response({'status': 'success', 'message': 'Road test started.'})
    
    @action(detail=True, methods=['post'])
    def complete_road_test(self, request, pk=None):
        """Complete road test for QC."""
        qc = self.get_object()
        
        qc.road_test_completed = True
        qc.road_test_completed_at = timezone.now()
        qc.road_test_notes = request.data.get('notes', qc.road_test_notes)
        qc.road_test_mileage = request.data.get('mileage')
        qc.save()
        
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
        old_status = job.status
        job.status = 'delivered'
        job.delivered_at = timezone.now()
        job.actual_completion = timezone.now()
        job.save()
        
        # Record status history
        JobStatusHistory.objects.create(
            job=job,
            from_status=old_status,
            to_status='delivered',
            changed_by=self.request.user,
            notes='Vehicle delivered to customer'
        )
    
    @action(detail=True, methods=['post'])
    def mark_delivered(self, request, pk=None):
        """Mark job as delivered with checklist confirmation."""
        checklist = self.get_object()
        job = checklist.job
        
        if job.status != 'ready':
            return Response(
                {'error': 'Job must be in ready status for delivery.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update checklist
        checklist.customer_signature_url = request.data.get('signature_url', '')
        checklist.keys_returned = request.data.get('keys_returned', True)
        checklist.documents_returned = request.data.get('documents_returned', True)
        checklist.valuables_returned = request.data.get('valuables_returned', True)
        checklist.vehicle_cleaned = request.data.get('vehicle_cleaned', True)
        checklist.final_notes = request.data.get('notes', '')
        checklist.save()
        
        # Deliver job
        old_status = job.status
        job.status = 'delivered'
        job.delivered_at = timezone.now()
        job.actual_completion = timezone.now()
        job.save()
        
        JobStatusHistory.objects.create(
            job=job,
            from_status=old_status,
            to_status='delivered',
            changed_by=request.user,
            notes='Vehicle delivered with checklist confirmation'
        )
        
        return Response(DeliveryChecklistSerializer(checklist).data)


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
    
    @action(detail=False, methods=['get'])
    def weekly_summary(self, request):
        """Get weekly time entry summary for all or specific technician."""
        technician_id = request.query_params.get('technician_id')
        
        # Get current week (Monday to Sunday)
        today = timezone.now().date()
        start_of_week = today - timedelta(days=today.weekday())
        end_of_week = start_of_week + timedelta(days=6)
        
        entries_query = TimeEntry.objects.filter(
            clock_in__date__gte=start_of_week,
            clock_in__date__lte=end_of_week
        )
        
        if technician_id:
            entries_query = entries_query.filter(technician_id=technician_id)
        
        # Group by day
        daily_summary = {}
        for i in range(7):
            day = start_of_week + timedelta(days=i)
            day_entries = entries_query.filter(clock_in__date=day)
            
            total_minutes = sum(e.duration_minutes or 0 for e in day_entries)
            billable_minutes = sum(
                e.duration_minutes or 0 for e in day_entries if e.is_billable
            )
            
            daily_summary[day.isoformat()] = {
                'total_hours': round(total_minutes / 60, 2),
                'billable_hours': round(billable_minutes / 60, 2),
                'entries_count': day_entries.count()
            }
        
        # Week totals
        all_entries = list(entries_query)
        total_minutes = sum(e.duration_minutes or 0 for e in all_entries)
        billable_minutes = sum(
            e.duration_minutes or 0 for e in all_entries if e.is_billable
        )
        
        return Response({
            'week_start': start_of_week.isoformat(),
            'week_end': end_of_week.isoformat(),
            'daily_summary': daily_summary,
            'week_totals': {
                'total_hours': round(total_minutes / 60, 2),
                'billable_hours': round(billable_minutes / 60, 2),
                'billable_percentage': round(
                    (billable_minutes / total_minutes * 100) if total_minutes > 0 else 0, 1
                )
            }
        })
    
    @action(detail=False, methods=['get'])
    def monthly_summary(self, request):
        """Get monthly time entry summary for all or specific technician."""
        technician_id = request.query_params.get('technician_id')
        month_str = request.query_params.get('month')  # Format: YYYY-MM
        
        if month_str:
            try:
                year, month = map(int, month_str.split('-'))
            except ValueError:
                return Response(
                    {'error': 'Invalid month format. Use YYYY-MM.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            today = timezone.now().date()
            year, month = today.year, today.month
        
        # Get month range
        start_date = datetime(year, month, 1).date()
        if month == 12:
            end_date = datetime(year + 1, 1, 1).date() - timedelta(days=1)
        else:
            end_date = datetime(year, month + 1, 1).date() - timedelta(days=1)
        
        entries_query = TimeEntry.objects.filter(
            clock_in__date__gte=start_date,
            clock_in__date__lte=end_date
        )
        
        if technician_id:
            entries_query = entries_query.filter(technician_id=technician_id)
        
        all_entries = list(entries_query)
        total_minutes = sum(e.duration_minutes or 0 for e in all_entries)
        billable_minutes = sum(
            e.duration_minutes or 0 for e in all_entries if e.is_billable
        )
        non_billable_minutes = total_minutes - billable_minutes
        
        # Group by entry type
        by_type = {}
        for entry in all_entries:
            entry_type = entry.entry_type or 'work'
            if entry_type not in by_type:
                by_type[entry_type] = {'count': 0, 'hours': 0}
            by_type[entry_type]['count'] += 1
            by_type[entry_type]['hours'] = round(
                by_type[entry_type]['hours'] + ((entry.duration_minutes or 0) / 60), 2
            )
        
        return Response({
            'month': f'{year}-{month:02d}',
            'start_date': start_date.isoformat(),
            'end_date': end_date.isoformat(),
            'total_hours': round(total_minutes / 60, 2),
            'billable_hours': round(billable_minutes / 60, 2),
            'non_billable_hours': round(non_billable_minutes / 60, 2),
            'billable_percentage': round(
                (billable_minutes / total_minutes * 100) if total_minutes > 0 else 0, 1
            ),
            'by_type': by_type,
            'entries_count': len(all_entries)
        })
    
    @action(detail=False, methods=['get'])
    def efficiency_report(self, request):
        """Calculate technician efficiency: actual time vs estimated time."""
        technician_id = request.query_params.get('technician_id')
        days = int(request.query_params.get('days', 30))
        
        start_date = timezone.now().date() - timedelta(days=days)
        
        # Get time entries
        entries_query = TimeEntry.objects.filter(
            clock_in__date__gte=start_date,
            clock_out__isnull=False
        )
        
        if technician_id:
            entries_query = entries_query.filter(technician_id=technician_id)
        
        # Calculate efficiency per job
        jobs_efficiency = {}
        for entry in entries_query.select_related('job'):
            job_id = entry.job_id
            if job_id not in jobs_efficiency:
                estimated_hours = entry.job.estimated_hours or 0
                jobs_efficiency[job_id] = {
                    'job_number': entry.job.job_number,
                    'estimated_hours': estimated_hours,
                    'actual_hours': 0,
                    'entries_count': 0
                }
            
            jobs_efficiency[job_id]['actual_hours'] += (entry.duration_minutes or 0) / 60
            jobs_efficiency[job_id]['entries_count'] += 1
        
        # Calculate efficiency ratios
        for job_data in jobs_efficiency.values():
            actual = job_data['actual_hours']
            estimated = job_data['estimated_hours']
            job_data['actual_hours'] = round(actual, 2)
            job_data['efficiency_percent'] = round(
                (estimated / actual * 100) if actual > 0 and estimated > 0 else 0, 1
            )
            job_data['variance_hours'] = round(actual - estimated, 2)
        
        # Overall efficiency
        total_estimated = sum(j['estimated_hours'] for j in jobs_efficiency.values())
        total_actual = sum(j['actual_hours'] for j in jobs_efficiency.values())
        overall_efficiency = round(
            (total_estimated / total_actual * 100) if total_actual > 0 and total_estimated > 0 else 0, 1
        )
        
        return Response({
            'period_days': days,
            'start_date': start_date.isoformat(),
            'overall_efficiency_percent': overall_efficiency,
            'total_estimated_hours': round(total_estimated, 2),
            'total_actual_hours': round(total_actual, 2),
            'jobs_analyzed': len(jobs_efficiency),
            'jobs': list(jobs_efficiency.values())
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
    """ViewSet for Bay Assignments with drag-drop and conflict detection."""
    queryset = BayAssignment.objects.all()
    serializer_class = BayAssignmentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['job', 'bay']
    
    def perform_create(self, serializer):
        """Create bay assignment with conflict detection."""
        bay = serializer.validated_data.get('bay')
        job = serializer.validated_data.get('job')
        
        # Check for bay conflicts
        conflicts = self._check_bay_conflicts(bay, job)
        if conflicts:
            raise serializers.ValidationError({
                'bay': f'Bay is already occupied during this time. {conflicts}'
            })
        
        # Update job's assigned bay
        job.assigned_bay = bay
        job.save(update_fields=['assigned_bay'])
        
        serializer.save(
            assigned_by=self.request.user,
            started_at=timezone.now()
        )
    
    def _check_bay_conflicts(self, bay, job):
        """Check if bay has conflicting assignments."""
        # Check if bay currently has an active job
        active_assignments = BayAssignment.objects.filter(
            bay=bay,
            ended_at__isnull=True
        ).exclude(job=job)
        
        if active_assignments.exists():
            active_job = active_assignments.first().job
            return f'Currently occupied by job {active_job.job_number}'
        
        return None
    
    @action(detail=True, methods=['post'])
    def reassign(self, request, pk=None):
        """Reassign job to different bay (drag-drop in Gantt)."""
        assignment = self.get_object()
        new_bay_id = request.data.get('new_bay_id')
        
        if not new_bay_id:
            return Response(
                {'error': 'new_bay_id is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            new_bay = Bay.objects.get(id=new_bay_id, is_active=True)
        except Bay.DoesNotExist:
            return Response(
                {'error': 'Bay not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check for conflicts
        conflicts = self._check_bay_conflicts(new_bay, assignment.job)
        if conflicts:
            return Response(
                {'error': f'Cannot reassign: {conflicts}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # End current assignment
        assignment.ended_at = timezone.now()
        assignment.save()
        
        # Create new assignment
        new_assignment = BayAssignment.objects.create(
            job=assignment.job,
            bay=new_bay,
            assigned_by=request.user,
            started_at=timezone.now()
        )
        
        # Update job's assigned bay
        assignment.job.assigned_bay = new_bay
        assignment.job.save(update_fields=['assigned_bay'])
        
        return Response({
            'status': 'success',
            'message': 'Job reassigned to new bay.',
            'new_assignment': BayAssignmentSerializer(new_assignment).data
        })
    
    @action(detail=True, methods=['post'])
    def release(self, request, pk=None):
        """Release bay assignment (job completed or moved)."""
        assignment = self.get_object()
        
        if assignment.ended_at:
            return Response(
                {'error': 'Assignment already ended.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        assignment.ended_at = timezone.now()
        assignment.save()
        
        # Clear job's assigned bay
        job = assignment.job
        job.assigned_bay = None
        job.save(update_fields=['assigned_bay'])
        
        return Response({
            'status': 'success',
            'message': 'Bay released.'
        })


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
    
    @action(detail=False, methods=['get'])
    def calendar(self, request):
        """Get calendar view of appointments."""
        # Get date range
        start_date_str = request.query_params.get('start_date')
        end_date_str = request.query_params.get('end_date')
        
        if not start_date_str or not end_date_str:
            # Default to current week
            start_date = timezone.now().date()
            end_date = start_date + timedelta(days=7)
        else:
            try:
                start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
                end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            except ValueError:
                return Response(
                    {'error': 'Invalid date format. Use YYYY-MM-DD.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        appointments = Appointment.objects.filter(
            appointment_date__gte=start_date,
            appointment_date__lte=end_date
        ).exclude(status='cancelled').order_by('appointment_date', 'appointment_time')
        
        # Group by date
        calendar_data = {}
        for appointment in appointments:
            date_key = appointment.appointment_date.isoformat()
            if date_key not in calendar_data:
                calendar_data[date_key] = []
            
            calendar_data[date_key].append({
                'id': appointment.id,
                'time': appointment.appointment_time.strftime('%H:%M') if appointment.appointment_time else None,
                'customer': appointment.customer.display_name,
                'vehicle': f"{appointment.vehicle.make} {appointment.vehicle.model}",
                'service': appointment.service_type.name if appointment.service_type else 'General Service',
                'status': appointment.status,
                'duration': appointment.estimated_duration_hours
            })
        
        return Response(calendar_data)
    
    @action(detail=False, methods=['get'])
    def available_slots(self, request):
        """Get available time slots for booking."""
        date_str = request.query_params.get('date')
        
        if not date_str:
            return Response(
                {'error': 'date parameter required (YYYY-MM-DD).'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'Invalid date format. Use YYYY-MM-DD.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get all time slots for the day
        from apps.operations.models import TimeSlot
        time_slots = TimeSlot.objects.filter(is_active=True).order_by('start_time')
        
        # Get booked appointments for that date
        booked_appointments = Appointment.objects.filter(
            appointment_date=target_date,
            status__in=['pending', 'confirmed']
        )
        
        booked_times = {apt.appointment_time for apt in booked_appointments if apt.appointment_time}
        
        # Calculate available slots
        available = []
        for slot in time_slots:
            is_available = slot.start_time not in booked_times
            available.append({
                'time': slot.start_time.strftime('%H:%M'),
                'label': slot.label,
                'duration_hours': slot.duration_hours,
                'is_available': is_available
            })
        
        return Response({
            'date': date_str,
            'slots': available
        })
    
    @action(detail=True, methods=['post'])
    def mark_no_show(self, request, pk=None):
        """Mark appointment as no-show."""
        appointment = self.get_object()
        
        if appointment.status not in ['pending', 'confirmed']:
            return Response(
                {'error': 'Can only mark pending or confirmed appointments as no-show.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        appointment.status = 'no_show'
        appointment.notes = f"{appointment.notes}\n\nNo-show marked by {request.user.get_full_name()} at {timezone.now()}"
        appointment.save()
        
        # Track no-show on customer record
        customer = appointment.customer
        if hasattr(customer, 'no_show_count'):
            customer.no_show_count = (customer.no_show_count or 0) + 1
            customer.save(update_fields=['no_show_count'])
        
        return Response({
            'status': 'success',
            'message': 'Appointment marked as no-show.'
        })
    
    @action(detail=True, methods=['post'])
    def send_reminder(self, request, pk=None):
        """Send reminder to customer about appointment."""
        appointment = self.get_object()
        
        if appointment.status not in ['pending', 'confirmed']:
            return Response(
                {'error': 'Can only send reminders for pending or confirmed appointments.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Trigger reminder notification
        from apps.notifications.services import send_appointment_reminder
        
        language = request.data.get('language', 'en')
        method = request.data.get('method')  # Override customer preference
        
        try:
            result = send_appointment_reminder(appointment, method=method, language=language)
            
            # Update last reminder sent
            appointment.reminder_sent_at = timezone.now()
            appointment.save(update_fields=['reminder_sent_at'])
            
            return Response({
                'status': 'success',
                'message': 'Reminder sent.',
                'notification': result
            })
        except Exception as e:
            return Response(
                {'error': f'Failed to send reminder: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


# ============================================================
# GANTT DASHBOARD
# ============================================================

class GanttDashboardView(APIView):
    """API endpoint for Gantt dashboard data."""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get all data for Gantt dashboard."""
        print("DEBUG: GanttDashboardView.get called")
        date_str = request.query_params.get('date', timezone.now().date().isoformat())
        
        try:
            target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            target_date = timezone.now().date()
        
        # Get bays with assignments
        print("DEBUG: Querying Bays...")
        # Explicitly using out_of_service field which exists in DB
        bays = Bay.objects.filter(is_active=True, out_of_service=False).order_by('sequence_order')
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
                'title': (job.service_category.name if job.service_category else None) or (job.customer_request[:50] if job.customer_request else 'No description'),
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
                'title': (job.service_category.name if job.service_category else None) or (job.customer_request[:50] if job.customer_request else 'No description'),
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
        period = request.query_params.get('period', 'today')  # today, week, month
        today = timezone.now().date()
        
        # Calculate date range
        if period == 'week':
            start_date = today - timedelta(days=7)
        elif period == 'month':
            start_date = today - timedelta(days=30)
        else:
            start_date = today
        
        # Job counts
        jobs_created = JobCard.objects.filter(created_at__date__gte=start_date).count()
        jobs_in_progress = JobCard.objects.filter(status='in_progress').count()
        jobs_pending_approval = JobCard.objects.filter(status='waiting_approval').count()
        jobs_ready = JobCard.objects.filter(status='ready').count()
        jobs_completed = JobCard.objects.filter(
            delivered_at__date__gte=start_date
        ).count()
        
        # Bay utilization
        total_bays = Bay.objects.filter(is_active=True, out_of_service=False).count()
        occupied_bays = Bay.objects.filter(current_status='occupied').count()
        bay_utilization = round((occupied_bays / total_bays * 100) if total_bays > 0 else 0, 1)
        
        # Average bay occupation time (in hours)
        recent_assignments = BayAssignment.objects.filter(
            ended_at__isnull=False,
            started_at__gte=timezone.now() - timedelta(days=7)
        )
        avg_bay_time = 0
        if recent_assignments.exists():
            total_minutes = sum(a.duration_minutes or 0 for a in recent_assignments)
            avg_bay_time = round(total_minutes / recent_assignments.count() / 60, 1)
        
        # Quotes
        quotes_sent = Quote.objects.filter(
            sent_at__date__gte=start_date
        ).count()
        quotes_approved = Quote.objects.filter(
            approved_at__date__gte=start_date
        ).count()
        quote_approval_rate = round(
            (quotes_approved / quotes_sent * 100) if quotes_sent > 0 else 0, 1
        )
        
        # Revenue (from invoices)
        from apps.finance.models import Invoice
        total_revenue = Invoice.objects.filter(
            issue_date__gte=start_date,
            status__in=['paid', 'partially_paid']
        ).aggregate(total=Sum('amount_paid'))['total'] or 0
        
        # Appointments
        appointments_total = Appointment.objects.filter(
            appointment_date__gte=start_date
        ).count()
        appointments_completed = Appointment.objects.filter(
            appointment_date__gte=start_date,
            status='completed'
        ).count()
        
        # Technician productivity
        from apps.users.models import User
        technicians = User.objects.filter(
            role__name__in=['Technician', 'Workshop Engineer']
        )
        tech_stats = []
        for tech in technicians:
            jobs_completed_by_tech = JobCard.objects.filter(
                assigned_technicians=tech,
                delivered_at__date__gte=start_date
            ).count()
            
            time_entries = TimeEntry.objects.filter(
                technician=tech,
                clock_in__date__gte=start_date,
                clock_out__isnull=False
            )
            total_hours = sum(e.duration_minutes or 0 for e in time_entries) / 60
            
            tech_stats.append({
                'id': tech.id,
                'name': tech.get_full_name(),
                'jobs_completed': jobs_completed_by_tech,
                'total_hours': round(total_hours, 1),
                'avg_time_per_job': round(
                    total_hours / jobs_completed_by_tech, 1
                ) if jobs_completed_by_tech > 0 else 0
            })
        
        # QC pass rate
        qc_checks = QCCheck.objects.filter(
            completed_at__date__gte=start_date
        )
        qc_passed = qc_checks.filter(status='passed').count()
        qc_total = qc_checks.count()
        qc_pass_rate = round((qc_passed / qc_total * 100) if qc_total > 0 else 0, 1)
        
        # Average turnaround time (check-in to delivery)
        completed_jobs = JobCard.objects.filter(
            delivered_at__date__gte=start_date,
            checked_in_at__isnull=False,
            delivered_at__isnull=False
        )
        avg_turnaround = 0
        if completed_jobs.exists():
            total_days = sum(
                (job.delivered_at - job.checked_in_at).days 
                for job in completed_jobs
            )
            avg_turnaround = round(total_days / completed_jobs.count(), 1)
        
        return Response({
            'period': period,
            'jobs': {
                'created': jobs_created,
                'in_progress': jobs_in_progress,
                'pending_approval': jobs_pending_approval,
                'ready': jobs_ready,
                'completed': jobs_completed,
            },
            'bays': {
                'total': total_bays,
                'occupied': occupied_bays,
                'utilization_percent': bay_utilization,
                'avg_occupation_hours': avg_bay_time,
            },
            'quotes': {
                'sent': quotes_sent,
                'approved': quotes_approved,
                'approval_rate_percent': quote_approval_rate,
            },
            'revenue': {
                'total': float(total_revenue),
                'currency': getattr(settings, 'DEFAULT_CURRENCY', 'AED'),
            },
            'appointments': {
                'total': appointments_total,
                'completed': appointments_completed,
            },
            'technicians': tech_stats,
            'quality': {
                'qc_checks': qc_total,
                'qc_passed': qc_passed,
                'qc_pass_rate_percent': qc_pass_rate,
            },
            'performance': {
                'avg_turnaround_days': avg_turnaround,
            }
        })


# ============================================================
# QUICK CUSTOMER SATISFACTION SURVEY
# ============================================================

class QuickCSSurveyViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Quick Customer Satisfaction surveys.
    
    Surveys are captured after job completion to gather customer feedback.
    """
    queryset = QuickCSSurvey.objects.all()
    serializer_class = QuickCSSurveySerializer
    permission_classes = [IsAuthenticated]
    ordering = ['-submitted_at']
    
    def get_queryset(self):
        queryset = QuickCSSurvey.objects.all()
        
        # Filter by job if provided
        job_id = self.request.query_params.get('job')
        if job_id:
            queryset = queryset.filter(job_id=job_id)
        
        # Filter by customer if provided
        customer_id = self.request.query_params.get('customer')
        if customer_id:
            queryset = queryset.filter(job__customer_id=customer_id)
        
        # Filter by satisfaction score
        min_score = self.request.query_params.get('min_score')
        if min_score:
            try:
                min_score_float = float(min_score)
                queryset = queryset.filter(
                    q1_advisor_satisfaction__gte=min_score_float,
                    q2_requests_completed__gte=min_score_float,
                    q3_wait_time_acceptable__gte=min_score_float,
                    q4_promise_time_met__gte=min_score_float,
                    q5_explanation_clear__gte=min_score_float,
                )
            except ValueError:
                pass
        
        return queryset
    
    def perform_create(self, serializer):
        """Auto-set submitted_at and create survey."""
        serializer.save()
    
    @action(detail=False, methods=['get'])
    def satisfaction_summary(self, request):
        """Get satisfaction statistics for dashboard."""
        queryset = self.get_queryset()
        surveys = list(queryset)
        
        if not surveys:
            return Response({
                'total_surveys': 0,
                'average_score': 0,
                'satisfied_count': 0,
                'unsatisfied_count': 0,
            })
        
        total_surveys = len(surveys)
        average_score = sum(s.overall_score() for s in surveys) / total_surveys
        satisfied = sum(1 for s in surveys if s.is_satisfied())
        unsatisfied = total_surveys - satisfied
        
        return Response({
            'total_surveys': total_surveys,
            'average_score': round(average_score, 2),
            'satisfied_count': satisfied,
            'unsatisfied_count': unsatisfied,
            'satisfaction_percentage': round((satisfied / total_surveys * 100) if total_surveys > 0 else 0, 2),
        })
    
    @action(detail=False, methods=['get'])
    def monthly_trends(self, request):
        """Get monthly satisfaction trends."""
        from django.db.models import Avg
        from datetime import timedelta
        from django.utils import timezone
        
        queryset = self.get_queryset()
        
        # Last 12 months
        trends = []
        for i in range(12):
            month_start = timezone.now() - timedelta(days=30*i + 30)
            month_end = timezone.now() - timedelta(days=30*i)
            
            month_surveys = queryset.filter(submitted_at__gte=month_start, submitted_at__lte=month_end)
            
            if month_surveys.exists():
                count = month_surveys.count()
                avg_score = sum(s.overall_score() for s in month_surveys) / count
                trends.append({
                    'month': month_start.strftime('%Y-%m'),
                    'count': count,
                    'average_score': round(avg_score, 2),
                })
        
        return Response({'trends': trends})


# ============================================================
# PRODUCTION GROUP MANAGEMENT (Large/Enterprise Tier)
# ============================================================

class ProductionGroupViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing production groups.
    Available only for Large and Enterprise tier workshops.
    """
    queryset = ProductionGroup.objects.filter(is_active=True)
    serializer_class = ProductionGroupSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['group_type', 'is_active']
    
    def get_queryset(self):
        """Filter groups by user's tenant."""
        user = self.request.user
        if user.is_superuser:
            return ProductionGroup.objects.all()
        if hasattr(user, 'tenant'):
            return ProductionGroup.objects.filter(
                tenant=user.tenant,
                is_active=True
            )
        return ProductionGroup.objects.none()
    
    def perform_create(self, serializer):
        """Assign tenant to new group."""
        if hasattr(self.request.user, 'tenant'):
            serializer.save(tenant=self.request.user.tenant)
        else:
            serializer.save()
    
    @action(detail=True, methods=['post'])
    def add_member(self, request, pk=None):
        """Add a technician to the production group."""
        group = self.get_object()
        technician_id = request.data.get('technician_id')
        role = request.data.get('role', 'technician')
        pay_rate = request.data.get('pay_rate')
        
        if not technician_id:
            return Response({
                'error': 'technician_id is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if can add member
        if not group.can_add_member():
            return Response({
                'error': f'Group has reached maximum capacity ({group.max_technicians})'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            from users.models import User
            technician = User.objects.get(id=technician_id, tenant=group.tenant)
            
            membership, created = GroupMembership.objects.get_or_create(
                group=group,
                technician=technician,
                defaults={
                    'role': role,
                    'pay_rate': pay_rate,
                    'is_active': True,
                }
            )
            
            if not created:
                membership.role = role
                membership.pay_rate = pay_rate
                membership.is_active = True
                membership.joined_at = timezone.now()
                membership.left_at = None
                membership.save()
            
            return Response({
                'success': True,
                'message': 'Member added to group',
                'data': GroupMembershipSerializer(membership).data
            }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)
        
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def remove_member(self, request, pk=None):
        """Remove a technician from the production group."""
        group = self.get_object()
        membership_id = request.data.get('membership_id')
        
        if not membership_id:
            return Response({
                'error': 'membership_id is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            membership = GroupMembership.objects.get(id=membership_id, group=group)
            membership.is_active = False
            membership.left_at = timezone.now()
            membership.save()
            
            return Response({
                'success': True,
                'message': 'Member removed from group',
                'data': GroupMembershipSerializer(membership).data
            })
        
        except GroupMembership.DoesNotExist:
            return Response({
                'error': 'Membership not found'
            }, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=True, methods=['get'])
    def members(self, request, pk=None):
        """Get all members in the production group."""
        group = self.get_object()
        memberships = group.members.filter(is_active=True)
        serializer = GroupMembershipSerializer(memberships, many=True)
        return Response({
            'success': True,
            'member_count': memberships.count(),
            'data': serializer.data
        })


class GroupMembershipViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing group memberships (technician-group relationships).
    """
    queryset = GroupMembership.objects.filter(is_active=True)
    serializer_class = GroupMembershipSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['group', 'technician', 'role']
    
    def get_queryset(self):
        """Filter memberships by user's tenant."""
        user = self.request.user
        if user.is_superuser:
            return GroupMembership.objects.filter(is_active=True)
        if hasattr(user, 'tenant'):
            return GroupMembership.objects.filter(
                group__tenant=user.tenant,
                is_active=True
            )
        return GroupMembership.objects.none()
    
    @action(detail=True, methods=['patch'])
    def update_pay_rate(self, request, pk=None):
        """Update technician pay rate for this group."""
        membership = self.get_object()
        new_pay_rate = request.data.get('pay_rate')
        override_rate = request.data.get('override_rate')
        
        if new_pay_rate is not None:
            membership.pay_rate = new_pay_rate
        
        if override_rate is not None:
            membership.override_rate = override_rate
        
        membership.save()
        serializer = self.get_serializer(membership)
        return Response({
            'success': True,
            'message': 'Pay rate updated',
            'data': serializer.data
        })


class ProductionObjectiveViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing production objectives.
    Tracks daily/weekly/monthly production targets and actuals.
    Implements 3-day alert system for consecutive misses.
    """
    queryset = ProductionObjective.objects.all()
    serializer_class = ProductionObjectiveSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['group', 'period_type', 'period_start']
    
    def get_queryset(self):
        """Filter objectives by user's tenant."""
        user = self.request.user
        if user.is_superuser:
            return ProductionObjective.objects.all()
        if hasattr(user, 'tenant'):
            return ProductionObjective.objects.filter(
                group__tenant=user.tenant
            )
        return ProductionObjective.objects.none()
    
    def perform_create(self, serializer):
        """Create new objective and check for consecutive misses."""
        objective = serializer.save()
        objective.calculate_productivity()
        objective.save()
    
    @action(detail=True, methods=['post'])
    def record_actuals(self, request, pk=None):
        """Record actual production figures for the period."""
        objective = self.get_object()
        
        actual_frh = request.data.get('actual_frh')
        actual_units = request.data.get('actual_units')
        actual_revenue = request.data.get('actual_revenue')
        
        if actual_frh is not None:
            objective.actual_frh = actual_frh
        if actual_units is not None:
            objective.actual_units = actual_units
        if actual_revenue is not None:
            objective.actual_revenue = actual_revenue
        
        # Recalculate productivity
        objective.calculate_productivity()
        
        # Check for consecutive misses (3-day rule)
        if not objective.is_met and objective.period_type == 'daily':
            objective.consecutive_misses += 1
            
            # Trigger call-in if 3 consecutive days missed
            if objective.consecutive_misses >= 3 and not objective.call_in_triggered:
                objective.call_in_triggered = True
                objective.call_in_date = timezone.now()
                objective.call_in_notes = request.data.get(
                    'call_in_notes',
                    f'Auto-triggered: 3 consecutive days of missed targets'
                )
        else:
            # Reset counter on successful day
            if objective.is_met:
                objective.consecutive_misses = 0
        
        objective.save()
        serializer = self.get_serializer(objective)
        return Response({
            'success': True,
            'message': 'Actuals recorded',
            'call_in_triggered': objective.call_in_triggered,
            'data': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def group_performance(self, request):
        """Get performance summary for a production group."""
        group_id = request.query_params.get('group_id')
        
        if not group_id:
            return Response({
                'error': 'group_id query parameter is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            group = ProductionGroup.objects.get(id=group_id, tenant=request.user.tenant)
            objectives = ProductionObjective.objects.filter(
                group=group,
                period_type='daily'
            ).order_by('-period_start')[:30]  # Last 30 days
            
            total_objectives = objectives.count()
            met_count = objectives.filter(is_met=True).count()
            miss_count = total_objectives - met_count
            
            # Calculate average productivity
            avg_productivity = 0
            if total_objectives > 0:
                avg_productivity = sum(o.productivity_percentage for o in objectives) / total_objectives
            
            # Check current alert status
            latest_objective = objectives.first()
            alert_status = None
            if latest_objective and latest_objective.consecutive_misses >= 2:
                alert_status = f'WARNING: {latest_objective.consecutive_misses} consecutive misses'
            if latest_objective and latest_objective.call_in_triggered:
                alert_status = 'ALERT: Call-in triggered'
            
            serializer = ProductionObjectiveSerializer(objectives, many=True)
            return Response({
                'success': True,
                'group_id': group_id,
                'total_objectives': total_objectives,
                'met_count': met_count,
                'miss_count': miss_count,
                'average_productivity': round(avg_productivity, 2),
                'alert_status': alert_status,
                'data': serializer.data
            })
        
        except ProductionGroup.DoesNotExist:
            return Response({
                'error': 'Production group not found'
            }, status=status.HTTP_404_NOT_FOUND)
