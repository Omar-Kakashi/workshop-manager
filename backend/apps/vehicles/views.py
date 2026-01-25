"""
Vehicles Views - Phase 2
"""
import requests
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone

from .models import Vehicle, VehiclePhoto, DamageMarker, VehicleDocument
from .serializers import (
    VehicleListSerializer,
    VehicleDetailSerializer,
    VehicleCreateUpdateSerializer,
    VehiclePhotoSerializer,
    DamageMarkerSerializer,
    VehicleDocumentSerializer,
    VINDecodeSerializer,
    VINDecodeResponseSerializer,
)


class VehicleViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Vehicle management.
    """
    queryset = Vehicle.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['license_plate', 'vin', 'make', 'model', 'customer__first_name', 'customer__last_name']
    ordering_fields = ['created_at', 'make', 'model', 'year', 'license_plate']
    ordering = ['-created_at']
    filterset_fields = ['customer', 'make', 'is_active']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return VehicleListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return VehicleCreateUpdateSerializer
        return VehicleDetailSerializer
    
    def get_queryset(self):
        queryset = Vehicle.objects.select_related('customer').all()
        
        if self.request.query_params.get('include_inactive') != 'true':
            queryset = queryset.filter(is_active=True)
        
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    def destroy(self, request, *args, **kwargs):
        """Soft delete."""
        vehicle = self.get_object()
        vehicle.is_active = False
        vehicle.save()
        return Response(status=status.HTTP_204_NO_CONTENT)
    
    @action(detail=True, methods=['get'])
    def service_history(self, request, pk=None):
        """Get service history for a vehicle."""
        vehicle = self.get_object()
        from apps.operations.serializers import JobCardListSerializer
        jobs = vehicle.get_service_history()[:50]
        serializer = JobCardListSerializer(jobs, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def active_jobs(self, request, pk=None):
        """Get active jobs for a vehicle."""
        vehicle = self.get_object()
        from apps.operations.serializers import JobCardListSerializer
        jobs = vehicle.get_active_jobs()
        serializer = JobCardListSerializer(jobs, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get', 'post'])
    def damage_markers(self, request, pk=None):
        """Get or add damage markers for a vehicle."""
        vehicle = self.get_object()
        
        if request.method == 'GET':
            markers = vehicle.damage_markers.filter(is_repaired=False)
            serializer = DamageMarkerSerializer(markers, many=True)
            return Response(serializer.data)
        
        elif request.method == 'POST':
            serializer = DamageMarkerSerializer(data={
                **request.data,
                'vehicle': vehicle.id
            })
            if serializer.is_valid():
                serializer.save(marked_by=request.user)
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def decode_vin(self, request, pk=None):
        """Decode VIN for a vehicle using NHTSA API."""
        vehicle = self.get_object()
        
        if not vehicle.vin:
            return Response(
                {'error': 'Vehicle has no VIN to decode.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        decoded_data = self._decode_vin_nhtsa(vehicle.vin)
        
        if decoded_data:
            vehicle.vin_decoded_data = decoded_data
            vehicle.vin_decoded_at = timezone.now()
            
            # Auto-fill fields if empty
            if not vehicle.make and decoded_data.get('make'):
                vehicle.make = decoded_data['make']
            if not vehicle.model and decoded_data.get('model'):
                vehicle.model = decoded_data['model']
            if not vehicle.year and decoded_data.get('year'):
                vehicle.year = decoded_data['year']
            if not vehicle.body_type and decoded_data.get('body_type'):
                vehicle.body_type = decoded_data['body_type']
            if not vehicle.engine_type and decoded_data.get('engine_type'):
                vehicle.engine_type = decoded_data['engine_type']
            if not vehicle.fuel_type and decoded_data.get('fuel_type'):
                vehicle.fuel_type = decoded_data['fuel_type']
            
            vehicle.save()
            
            return Response({
                'status': 'success',
                'data': decoded_data
            })
        
        return Response(
            {'error': 'Failed to decode VIN.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    @action(detail=False, methods=['post'])
    def decode_vin_lookup(self, request):
        """Decode VIN without saving to a vehicle - for lookup purposes."""
        serializer = VINDecodeSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        vin = serializer.validated_data['vin']
        decoded_data = self._decode_vin_nhtsa(vin)
        
        if decoded_data:
            return Response({
                'status': 'success',
                'data': decoded_data
            })
        
        return Response(
            {'error': 'Failed to decode VIN.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    def _decode_vin_nhtsa(self, vin):
        """Decode VIN using NHTSA API (free)."""
        try:
            url = f"https://vpic.nhtsa.dot.gov/api/vehicles/decodevin/{vin}?format=json"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                results = data.get('Results', [])
                
                decoded = {'raw_data': {}}
                
                for item in results:
                    variable = item.get('Variable', '')
                    value = item.get('Value', '')
                    
                    if value and value.strip():
                        decoded['raw_data'][variable] = value
                        
                        # Map to our fields
                        if variable == 'Make':
                            decoded['make'] = value
                        elif variable == 'Model':
                            decoded['model'] = value
                        elif variable == 'Model Year':
                            try:
                                decoded['year'] = int(value)
                            except ValueError:
                                pass
                        elif variable == 'Body Class':
                            decoded['body_type'] = value
                        elif variable == 'Engine Type':
                            decoded['engine_type'] = value
                        elif variable == 'Displacement (L)':
                            decoded['engine_size'] = f"{value}L"
                        elif variable == 'Fuel Type - Primary':
                            decoded['fuel_type'] = value.lower()
                        elif variable == 'Transmission Style':
                            decoded['transmission'] = value.lower()
                        elif variable == 'Drive Type':
                            decoded['drive_type'] = value
                        elif variable == 'Doors':
                            try:
                                decoded['doors'] = int(value)
                            except ValueError:
                                pass
                
                return decoded
        except Exception as e:
            print(f"VIN decode error: {e}")
        
        return None


class VehiclePhotoViewSet(viewsets.ModelViewSet):
    """ViewSet for Vehicle Photos."""
    queryset = VehiclePhoto.objects.all()
    serializer_class = VehiclePhotoSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = VehiclePhoto.objects.all()
        vehicle_id = self.request.query_params.get('vehicle')
        if vehicle_id:
            queryset = queryset.filter(vehicle_id=vehicle_id)
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(uploaded_by=self.request.user)


class DamageMarkerViewSet(viewsets.ModelViewSet):
    """ViewSet for Damage Markers."""
    queryset = DamageMarker.objects.all()
    serializer_class = DamageMarkerSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = DamageMarker.objects.all()
        vehicle_id = self.request.query_params.get('vehicle')
        if vehicle_id:
            queryset = queryset.filter(vehicle_id=vehicle_id)
        
        # Filter by repaired status
        repaired = self.request.query_params.get('repaired')
        if repaired == 'true':
            queryset = queryset.filter(is_repaired=True)
        elif repaired == 'false':
            queryset = queryset.filter(is_repaired=False)
        
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(marked_by=self.request.user)
    
    @action(detail=True, methods=['post'])
    def mark_repaired(self, request, pk=None):
        """Mark a damage as repaired."""
        marker = self.get_object()
        job_id = request.data.get('job_id')
        
        marker.is_repaired = True
        marker.repaired_at = timezone.now()
        if job_id:
            from apps.operations.models import JobCard
            try:
                marker.repaired_job = JobCard.objects.get(id=job_id)
            except JobCard.DoesNotExist:
                pass
        marker.save()
        
        return Response({
            'status': 'success',
            'message': 'Damage marked as repaired.'
        })


class VehicleDocumentViewSet(viewsets.ModelViewSet):
    """ViewSet for Vehicle Documents."""
    queryset = VehicleDocument.objects.all()
    serializer_class = VehicleDocumentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = VehicleDocument.objects.all()
        vehicle_id = self.request.query_params.get('vehicle')
        if vehicle_id:
            queryset = queryset.filter(vehicle_id=vehicle_id)
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(uploaded_by=self.request.user)
