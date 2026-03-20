"""
Inventory Views - Phase 3
Complete inventory management API with stock control, PO management, and parts integration.
"""
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db.models import Sum, Q, F
from decimal import Decimal

from .models import (
    PartCategory, Supplier, Warehouse, Part, Stock,
    StockMovement, PurchaseOrder, PurchaseOrderItem, StockAlert
)
from .serializers import (
    PartCategorySerializer, SupplierSerializer, SupplierCreateSerializer,
    WarehouseSerializer, PartListSerializer, PartDetailSerializer,
    PartCreateSerializer, StockSerializer, StockMovementSerializer,
    StockMovementCreateSerializer, PurchaseOrderListSerializer,
    PurchaseOrderDetailSerializer, PurchaseOrderCreateSerializer,
    PurchaseOrderItemSerializer, StockAlertSerializer
)


# ============================================================
# PART CATEGORIES
# ============================================================

class PartCategoryViewSet(viewsets.ModelViewSet):
    """ViewSet for Part Categories."""
    queryset = PartCategory.objects.filter(is_active=True)
    serializer_class = PartCategorySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    search_fields = ['name', 'description']
    filterset_fields = ['parent', 'is_active']
    
    @action(detail=False, methods=['get'])
    def tree(self, request):
        """Get category tree structure."""
        root_categories = PartCategory.objects.filter(
            parent__isnull=True,
            is_active=True
        ).order_by('sort_order')
        
        def build_tree(category):
            return {
                'id': category.id,
                'name': category.name,
                'icon': category.icon,
                'color': category.color,
                'parts_count': category.parts.filter(is_active=True).count(),
                'children': [
                    build_tree(child)
                    for child in category.subcategories.filter(is_active=True).order_by('sort_order')
                ]
            }
        
        tree = [build_tree(cat) for cat in root_categories]
        return Response(tree)


# ============================================================
# SUPPLIERS
# ============================================================

class SupplierViewSet(viewsets.ModelViewSet):
    """ViewSet for Suppliers."""
    queryset = Supplier.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'code', 'contact_person', 'email']
    filterset_fields = ['is_active', 'is_preferred', 'payment_terms']
    ordering_fields = ['name', 'code', 'rating', 'created_at']
    ordering = ['name']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return SupplierCreateSerializer
        return SupplierSerializer
    
    @action(detail=True, methods=['get'])
    def parts(self, request, pk=None):
        """Get all parts from this supplier."""
        supplier = self.get_object()
        parts = Part.objects.filter(default_supplier=supplier, is_active=True)
        serializer = PartListSerializer(parts, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def purchase_orders(self, request, pk=None):
        """Get all purchase orders for this supplier."""
        supplier = self.get_object()
        pos = supplier.purchase_orders.all().order_by('-order_date')
        serializer = PurchaseOrderListSerializer(pos, many=True)
        return Response(serializer.data)


# ============================================================
# WAREHOUSES
# ============================================================

class WarehouseViewSet(viewsets.ModelViewSet):
    """ViewSet for Warehouses."""
    queryset = Warehouse.objects.filter(is_active=True)
    serializer_class = WarehouseSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_main', 'is_active']
    
    @action(detail=True, methods=['get'])
    def inventory(self, request, pk=None):
        """Get complete inventory for this warehouse."""
        warehouse = self.get_object()
        stocks = warehouse.stocks.select_related('part', 'part__category').filter(
            part__is_active=True
        )
        
        # Group by category
        inventory_by_category = {}
        for stock in stocks:
            category = stock.part.category.name
            if category not in inventory_by_category:
                inventory_by_category[category] = []
            
            inventory_by_category[category].append({
                'part_number': stock.part.part_number,
                'part_name': stock.part.name,
                'quantity_on_hand': stock.quantity_on_hand,
                'available': stock.available_quantity,
                'value': stock.quantity_on_hand * stock.part.cost_price,
                'bin_location': stock.bin_location
            })
        
        return Response(inventory_by_category)
    
    @action(detail=True, methods=['get'])
    def low_stock(self, request, pk=None):
        """Get low stock items in this warehouse."""
        warehouse = self.get_object()
        low_stock_parts = []
        
        for stock in warehouse.stocks.select_related('part'):
            if stock.part.is_low_stock:
                low_stock_parts.append({
                    'part_number': stock.part.part_number,
                    'part_name': stock.part.name,
                    'current_stock': stock.quantity_on_hand,
                    'minimum_level': stock.part.minimum_stock_level,
                    'reorder_quantity': stock.part.reorder_quantity,
                    'supplier': stock.part.default_supplier.name if stock.part.default_supplier else None
                })
        
        return Response(low_stock_parts)


# ============================================================
# PARTS
# ============================================================

class PartViewSet(viewsets.ModelViewSet):
    """ViewSet for Parts with comprehensive inventory management."""
    queryset = Part.objects.filter(is_active=True)
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['part_number', 'name', 'barcode', 'sku', 'manufacturer_part_number']
    filterset_fields = ['category', 'part_type', 'default_supplier', 'is_active']
    ordering_fields = ['part_number', 'name', 'cost_price', 'selling_price', 'created_at']
    ordering = ['part_number']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return PartListSerializer
        elif self.action == 'create':
            return PartCreateSerializer
        return PartDetailSerializer
    
    def get_queryset(self):
        queryset = Part.objects.select_related(
            'category', 'default_supplier'
        ).prefetch_related('stocks')
        
        # Filter by low stock
        if self.request.query_params.get('low_stock') == 'true':
            # This requires annotation
            return queryset.filter(
                id__in=[p.id for p in queryset if p.is_low_stock]
            )
        
        return queryset.filter(is_active=True)
    
    @action(detail=True, methods=['get'])
    def stock_history(self, request, pk=None):
        """Get stock movement history for this part."""
        part = self.get_object()
        days = int(request.query_params.get('days', 30))
        
        start_date = timezone.now() - timezone.timedelta(days=days)
        movements = part.movements.filter(
            performed_at__gte=start_date
        ).order_by('-performed_at')
        
        serializer = StockMovementSerializer(movements, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def adjust_price(self, request, pk=None):
        """Adjust cost/selling price."""
        part = self.get_object()
        
        if 'cost_price' in request.data:
            part.cost_price = request.data['cost_price']
        
        if 'selling_price' in request.data:
            part.selling_price = request.data['selling_price']
        
        if 'markup_percentage' in request.data:
            part.markup_percentage = request.data['markup_percentage']
            # Recalculate selling price
            part.selling_price = part.calculate_selling_price()
        
        part.save()
        
        return Response({
            'status': 'success',
            'part_number': part.part_number,
            'cost_price': part.cost_price,
            'selling_price': part.selling_price,
            'markup_percentage': part.markup_percentage
        })
    
    @action(detail=True, methods=['post'])
    def set_reorder_point(self, request, pk=None):
        """Set minimum stock level and reorder quantity."""
        part = self.get_object()
        
        part.minimum_stock_level = request.data.get('minimum_stock_level', part.minimum_stock_level)
        part.reorder_quantity = request.data.get('reorder_quantity', part.reorder_quantity)
        part.save()
        
        # Check if now low stock
        if part.is_low_stock:
            # Create alert if doesn't exist
            StockAlert.objects.get_or_create(
                part=part,
                warehouse=None,
                is_resolved=False,
                defaults={
                    'alert_type': 'low_stock',
                    'current_quantity': part.total_stock,
                    'minimum_quantity': part.minimum_stock_level
                }
            )
        
        return Response({
            'status': 'success',
            'minimum_stock_level': part.minimum_stock_level,
            'reorder_quantity': part.reorder_quantity,
            'current_stock': part.total_stock,
            'is_low_stock': part.is_low_stock
        })
    
    @action(detail=False, methods=['get'])
    def low_stock_report(self, request):
        """Get all low stock parts."""
        parts = Part.objects.filter(is_active=True)
        low_stock_parts = [
            {
                'id': p.id,
                'part_number': p.part_number,
                'name': p.name,
                'current_stock': p.total_stock,
                'minimum_level': p.minimum_stock_level,
                'reorder_quantity': p.reorder_quantity,
                'supplier': p.default_supplier.name if p.default_supplier else None,
                'supplier_id': p.default_supplier.id if p.default_supplier else None,
                'cost_price': p.cost_price
            }
            for p in parts if p.is_low_stock
        ]
        
        return Response({
            'low_stock_count': len(low_stock_parts),
            'parts': low_stock_parts
        })
    
    @action(detail=False, methods=['get'])
    def price_analysis(self, request):
        """Analyze pricing across all parts."""
        parts = Part.objects.filter(is_active=True)
        
        total_inventory_value = sum(
            p.total_stock * p.cost_price for p in parts
        )
        
        total_retail_value = sum(
            p.total_stock * p.selling_price for p in parts
        )
        
        avg_markup = sum(
            p.markup_percentage for p in parts if p.markup_percentage
        ) / len([p for p in parts if p.markup_percentage]) if parts else 0
        
        return Response({
            'total_parts': parts.count(),
            'total_inventory_value': round(total_inventory_value, 2),
            'total_retail_value': round(total_retail_value, 2),
            'potential_profit': round(total_retail_value - total_inventory_value, 2),
            'average_markup_percent': round(avg_markup, 2)
        })


# ============================================================
# STOCK & STOCK MOVEMENTS
# ============================================================

class StockViewSet(viewsets.ModelViewSet):
    """ViewSet for Stock levels."""
    queryset = Stock.objects.all()
    serializer_class = StockSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['part', 'warehouse']
    
    @action(detail=True, methods=['post'])
    def adjust(self, request, pk=None):
        """Adjust stock quantity (stock take/correction)."""
        stock = self.get_object()
        
        new_quantity = Decimal(request.data.get('new_quantity', 0))
        reason = request.data.get('reason', '')
        
        # Calculate difference
        difference = new_quantity - stock.quantity_on_hand
        
        # Create stock movement
        movement = StockMovement.objects.create(
            part=stock.part,
            warehouse=stock.warehouse,
            movement_type='adjustment',
            quantity=difference,
            unit_cost=stock.part.cost_price,
            reference_number=f"ADJ-{timezone.now().strftime('%Y%m%d%H%M%S')}",
            notes=reason,
            performed_by=request.user,
            balance_after=new_quantity
        )
        
        # Update stock
        stock.quantity_on_hand = new_quantity
        stock.last_counted_at = timezone.now()
        stock.last_counted_by = request.user
        stock.save()
        
        return Response({
            'status': 'success',
            'message': f'Stock adjusted by {difference}',
            'new_quantity': stock.quantity_on_hand,
            'movement_id': movement.id
        })
    
    @action(detail=True, methods=['post'])
    def reserve(self, request, pk=None):
        """Reserve stock for a job."""
        stock = self.get_object()
        quantity_to_reserve = Decimal(request.data.get('quantity', 0))
        job_id = request.data.get('job_id')
        
        if quantity_to_reserve > stock.available_quantity:
            return Response(
                {'error': f'Insufficient stock. Available: {stock.available_quantity}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        stock.quantity_reserved += quantity_to_reserve
        stock.save()
        
        return Response({
            'status': 'success',
            'reserved': quantity_to_reserve,
            'total_reserved': stock.quantity_reserved,
            'available': stock.available_quantity
        })


class StockMovementViewSet(viewsets.ModelViewSet):
    """ViewSet for Stock Movements."""
    queryset = StockMovement.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['part', 'warehouse', 'movement_type', 'job']
    ordering = ['-performed_at']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return StockMovementCreateSerializer
        return StockMovementSerializer
    
    def perform_create(self, serializer):
        """Create movement and update stock."""
        movement = serializer.save(performed_by=self.request.user)
        
        # Get or create stock record
        stock, created = Stock.objects.get_or_create(
            part=movement.part,
            warehouse=movement.warehouse,
            defaults={'quantity_on_hand': 0}
        )
        
        # Update stock quantity
        stock.quantity_on_hand += movement.quantity
        stock.save()
        
        # Update movement balance
        movement.balance_after = stock.quantity_on_hand
        movement.save()
        
        # Check for low stock alert
        if movement.part.is_low_stock:
            StockAlert.objects.get_or_create(
                part=movement.part,
                warehouse=movement.warehouse,
                is_resolved=False,
                defaults={
                    'alert_type': 'low_stock',
                    'current_quantity': movement.part.total_stock,
                    'minimum_quantity': movement.part.minimum_stock_level
                }
            )
    
    @action(detail=False, methods=['post'])
    def issue_to_job(self, request):
        """Issue parts to a job card."""
        part_id = request.data.get('part_id')
        warehouse_id = request.data.get('warehouse_id')
        job_id = request.data.get('job_id')
        quantity = Decimal(request.data.get('quantity', 0))
        
        try:
            part = Part.objects.get(id=part_id)
            warehouse = Warehouse.objects.get(id=warehouse_id)
            stock = Stock.objects.get(part=part, warehouse=warehouse)
        except (Part.DoesNotExist, Warehouse.DoesNotExist, Stock.DoesNotExist) as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check availability
        if quantity > stock.available_quantity:
            return Response(
                {'error': f'Insufficient stock. Available: {stock.available_quantity}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create movement (negative quantity for issue)
        movement = StockMovement.objects.create(
            part=part,
            warehouse=warehouse,
            movement_type='issue',
            quantity=-quantity,
            unit_cost=part.cost_price,
            reference_number=f"ISSUE-{timezone.now().strftime('%Y%m%d%H%M%S')}",
            job_id=job_id,
            performed_by=request.user,
            notes=f"Issued to job #{job_id}"
        )
        
        # Update stock
        stock.quantity_on_hand -= quantity
        if stock.quantity_reserved >= quantity:
            stock.quantity_reserved -= quantity
        stock.save()
        
        movement.balance_after = stock.quantity_on_hand
        movement.save()
        
        return Response({
            'status': 'success',
            'message': f'{quantity} {part.unit_of_measure} issued',
            'movement_id': movement.id,
            'remaining_stock': stock.quantity_on_hand
        })
    
    @action(detail=False, methods=['get'])
    def daily_summary(self, request):
        """Get daily stock movement summary."""
        date_str = request.query_params.get('date', timezone.now().date().isoformat())
        target_date = timezone.datetime.strptime(date_str, '%Y-%m-%d').date()
        
        movements = StockMovement.objects.filter(
            performed_at__date=target_date
        )
        
        summary = {
            'date': date_str,
            'total_movements': movements.count(),
            'by_type': {},
            'total_value_in': 0,
            'total_value_out': 0
        }
        
        for movement_type in ['purchase', 'issue', 'return', 'adjustment', 'transfer', 'damage']:
            type_movements = movements.filter(movement_type=movement_type)
            count = type_movements.count()
            value = sum(
                abs(m.quantity * m.unit_cost) for m in type_movements
            )
            
            summary['by_type'][movement_type] = {
                'count': count,
                'value': round(value, 2)
            }
            
            if movement_type in ['purchase', 'return']:
                summary['total_value_in'] += value
            elif movement_type in ['issue', 'damage']:
                summary['total_value_out'] += value
        
        return Response(summary)


# ============================================================
# PURCHASE ORDERS
# ============================================================

class PurchaseOrderViewSet(viewsets.ModelViewSet):
    """ViewSet for Purchase Orders."""
    queryset = PurchaseOrder.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['supplier', 'warehouse', 'status']
    ordering = ['-order_date', '-po_number']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return PurchaseOrderListSerializer
        elif self.action == 'create':
            return PurchaseOrderCreateSerializer
        return PurchaseOrderDetailSerializer
    
    def get_queryset(self):
        return PurchaseOrder.objects.select_related(
            'supplier', 'warehouse', 'created_by'
        ).prefetch_related('items__part')
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    @action(detail=True, methods=['post'])
    def send_to_supplier(self, request, pk=None):
        """Mark PO as sent to supplier."""
        po = self.get_object()
        
        if po.status != 'draft':
            return Response(
                {'error': 'Only draft POs can be sent.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        po.status = 'sent'
        po.save()
        
        # Update parts on_order quantity
        for item in po.items.all():
            stock, _ = Stock.objects.get_or_create(
                part=item.part,
                warehouse=po.warehouse
            )
            stock.quantity_on_order += item.quantity_ordered
            stock.save()
        
        return Response({
            'status': 'success',
            'message': 'PO sent to supplier',
            'po_number': po.po_number
        })
    
    @action(detail=True, methods=['post'])
    def receive_items(self, request, pk=None):
        """Receive items from purchase order."""
        po = self.get_object()
        received_items = request.data.get('items', [])
        
        if not received_items:
            return Response(
                {'error': 'items array required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        movements_created = []
        
        for item_data in received_items:
            item_id = item_data.get('item_id')
            quantity_received = Decimal(item_data.get('quantity_received', 0))
            
            try:
                po_item = PurchaseOrderItem.objects.get(id=item_id, purchase_order=po)
            except PurchaseOrderItem.DoesNotExist:
                continue
            
            if quantity_received <= 0 or quantity_received > po_item.quantity_pending:
                continue
            
            # Create stock movement
            movement = StockMovement.objects.create(
                part=po_item.part,
                warehouse=po.warehouse,
                movement_type='purchase',
                quantity=quantity_received,
                unit_cost=po_item.unit_price,
                reference_number=po.po_number,
                purchase_order=po,
                performed_by=request.user,
                notes=f"Received from PO {po.po_number}"
            )
            
            # Update stock
            stock, _ = Stock.objects.get_or_create(
                part=po_item.part,
                warehouse=po.warehouse
            )
            stock.quantity_on_hand += quantity_received
            stock.quantity_on_order -= quantity_received
            if stock.quantity_on_order < 0:
                stock.quantity_on_order = 0
            stock.save()
            
            movement.balance_after = stock.quantity_on_hand
            movement.save()
            
            # Update PO item
            po_item.quantity_received += quantity_received
            po_item.save()
            
            movements_created.append(movement.id)
        
        # Update PO status
        all_items = po.items.all()
        if all(item.quantity_received >= item.quantity_ordered for item in all_items):
            po.status = 'received'
            po.actual_delivery_date = timezone.now().date()
        elif any(item.quantity_received > 0 for item in all_items):
            po.status = 'partially_received'
        
        po.save()
        
        return Response({
            'status': 'success',
            'message': f'{len(movements_created)} items received',
            'movements': movements_created,
            'po_status': po.status
        })
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel purchase order."""
        po = self.get_object()
        
        if po.status in ['received', 'cancelled']:
            return Response(
                {'error': f'Cannot cancel PO with status: {po.status}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Remove from on_order quantities
        for item in po.items.all():
            stock = Stock.objects.filter(
                part=item.part,
                warehouse=po.warehouse
            ).first()
            if stock:
                stock.quantity_on_order -= (item.quantity_ordered - item.quantity_received)
                if stock.quantity_on_order < 0:
                    stock.quantity_on_order = 0
                stock.save()
        
        po.status = 'cancelled'
        po.save()
        
        return Response({
            'status': 'success',
            'message': 'PO cancelled'
        })


# ============================================================
# STOCK ALERTS
# ============================================================

class StockAlertViewSet(viewsets.ModelViewSet):
    """ViewSet for Stock Alerts."""
    queryset = StockAlert.objects.all()
    serializer_class = StockAlertSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['part', 'warehouse', 'alert_type', 'is_resolved']
    ordering = ['-created_at']
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        """Get all active (unresolved) alerts."""
        alerts = StockAlert.objects.filter(is_resolved=False).order_by('-created_at')
        serializer = self.get_serializer(alerts, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def resolve(self, request, pk=None):
        """Mark alert as resolved."""
        alert = self.get_object()
        alert.is_resolved = True
        alert.resolved_at = timezone.now()
        alert.save()
        
        return Response({
            'status': 'success',
            'message': 'Alert resolved'
        })
    
    @action(detail=False, methods=['post'])
    def generate_alerts(self, request):
        """Manually trigger alert generation for all low stock parts."""
        parts = Part.objects.filter(is_active=True)
        alerts_created = 0
        
        for part in parts:
            if part.is_low_stock:
                alert, created = StockAlert.objects.get_or_create(
                    part=part,
                    warehouse=None,
                    is_resolved=False,
                    defaults={
                        'alert_type': 'low_stock',
                        'current_quantity': part.total_stock,
                        'minimum_quantity': part.minimum_stock_level
                    }
                )
                if created:
                    alerts_created += 1
        
        return Response({
            'status': 'success',
            'alerts_created': alerts_created
        })
