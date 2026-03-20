"""
Customers Views - Phase 2
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend

from .models import Customer, CustomerNote, CustomerDocument, CustomerRetentionTracking
from .serializers import (
    CustomerListSerializer,
    CustomerDetailSerializer,
    CustomerCreateUpdateSerializer,
    CustomerNoteSerializer,
    CustomerDocumentSerializer,
    CustomerRetentionTrackingSerializer,
)


class CustomerViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Customer management.
    
    list: Get all customers
    retrieve: Get customer detail
    create: Create new customer
    update: Update customer
    destroy: Soft delete customer
    """
    queryset = Customer.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['first_name', 'last_name', 'email', 'phone', 'company_name', 'customer_number']
    ordering_fields = ['created_at', 'first_name', 'last_name', 'company_name']
    ordering = ['-created_at']
    filterset_fields = ['customer_type', 'is_active', 'is_blacklisted', 'is_corporate_account']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return CustomerListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return CustomerCreateUpdateSerializer
        return CustomerDetailSerializer
    
    def get_queryset(self):
        queryset = Customer.objects.all()
        
        # Filter by active only unless specified
        if self.request.query_params.get('include_inactive') != 'true':
            queryset = queryset.filter(is_active=True)
        
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    def destroy(self, request, *args, **kwargs):
        """Soft delete - set is_active to False."""
        customer = self.get_object()
        customer.is_active = False
        customer.save()
        return Response(status=status.HTTP_204_NO_CONTENT)
    
    @action(detail=True, methods=['get'])
    def vehicles(self, request, pk=None):
        """Get all vehicles for a customer."""
        customer = self.get_object()
        from apps.vehicles.serializers import VehicleListSerializer
        vehicles = customer.vehicles.filter(is_active=True)
        serializer = VehicleListSerializer(vehicles, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def jobs(self, request, pk=None):
        """Get all jobs for a customer."""
        customer = self.get_object()
        from apps.operations.serializers import JobCardListSerializer
        jobs = customer.jobs.all()[:20]  # Last 20 jobs
        serializer = JobCardListSerializer(jobs, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def add_note(self, request, pk=None):
        """Add a note to customer."""
        customer = self.get_object()
        serializer = CustomerNoteSerializer(data={
            **request.data,
            'customer': customer.id
        })
        if serializer.is_valid():
            serializer.save(created_by=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def blacklist(self, request, pk=None):
        """Blacklist a customer."""
        customer = self.get_object()
        reason = request.data.get('reason', '')
        
        customer.is_blacklisted = True
        customer.blacklist_reason = reason
        customer.save()
        
        return Response({
            'status': 'success',
            'message': f'Customer {customer.display_name} has been blacklisted.'
        })
    
    @action(detail=True, methods=['post'])
    def unblacklist(self, request, pk=None):
        """Remove customer from blacklist."""
        customer = self.get_object()
        
        customer.is_blacklisted = False
        customer.blacklist_reason = ''
        customer.save()
        
        return Response({
            'status': 'success',
            'message': f'Customer {customer.display_name} has been removed from blacklist.'
        })
    
    @action(detail=True, methods=['get'])
    def retention_status(self, request, pk=None):
        """Get retention status for a single customer."""
        customer = self.get_object()
        return Response({
            'customer_id': str(customer.id),
            'display_name': customer.display_name,
            'retention_status': customer.get_retention_status(),
            'is_retention_risk': customer.is_retention_risk,
            'visit_count': customer.get_visit_count(),
            'last_visit_date': customer.get_last_visit_date(),
            'total_spent': str(customer.get_total_spent()),
        })
    
    @action(detail=False, methods=['get'])
    def at_risk_customers(self, request):
        """Get all customers at risk of churn (no visit in 6+ months)."""
        at_risk = []
        for customer in self.get_queryset():
            if customer.is_retention_risk:
                at_risk.append({
                    'id': str(customer.id),
                    'display_name': customer.display_name,
                    'retention_status': customer.get_retention_status(),
                    'last_visit_date': customer.get_last_visit_date(),
                    'visit_count': customer.get_visit_count(),
                })
        return Response({
            'count': len(at_risk),
            'customers': at_risk
        })
    
    @action(detail=False, methods=['get'])
    def retention_summary(self, request):
        """Get retention summary for dashboard."""
        queryset = self.get_queryset()
        active_count = sum(1 for c in queryset if c.get_retention_status() == 'active')
        at_risk_count = sum(1 for c in queryset if c.get_retention_status() == 'at_risk')
        inactive_count = sum(1 for c in queryset if c.get_retention_status() == 'inactive')
        
        return Response({
            'total_customers': queryset.count(),
            'active_customers': active_count,
            'at_risk_customers': at_risk_count,
            'inactive_customers': inactive_count,
            'at_risk_percentage': round((at_risk_count / queryset.count() * 100) if queryset.count() > 0 else 0, 2),
        })


class CustomerNoteViewSet(viewsets.ModelViewSet):
    """ViewSet for Customer Notes."""
    queryset = CustomerNote.objects.all()
    serializer_class = CustomerNoteSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = CustomerNote.objects.all()
        customer_id = self.request.query_params.get('customer')
        if customer_id:
            queryset = queryset.filter(customer_id=customer_id)
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class CustomerDocumentViewSet(viewsets.ModelViewSet):
    """ViewSet for Customer Documents."""
    queryset = CustomerDocument.objects.all()
    serializer_class = CustomerDocumentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = CustomerDocument.objects.all()
        customer_id = self.request.query_params.get('customer')
        if customer_id:
            queryset = queryset.filter(customer_id=customer_id)
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(uploaded_by=self.request.user)


class CustomerRetentionTrackingViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing customer retention tracking data."""
    queryset = CustomerRetentionTracking.objects.all()
    serializer_class = CustomerRetentionTrackingSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = CustomerRetentionTracking.objects.all()
        customer_id = self.request.query_params.get('customer')
        if customer_id:
            queryset = queryset.filter(customer_id=customer_id)
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        return queryset
    
    @action(detail=False, methods=['post'])
    def update_all_metrics(self, request):
        """Force update all retention metrics (admin function)."""
        count = 0
        for tracking in self.get_queryset():
            tracking.update_metrics()
            count += 1
        return Response({
            'status': 'success',
            'updated_count': count,
            'message': f'Updated retention metrics for {count} customers.'
        })
