"""
Inventory Serializers - Phase 3
"""
from rest_framework import serializers
from .models import (
    PartCategory, Supplier, Warehouse, Part, Stock,
    StockMovement, PurchaseOrder, PurchaseOrderItem, StockAlert
)


class PartCategorySerializer(serializers.ModelSerializer):
    """Serializer for Part Categories."""
    subcategories_count = serializers.SerializerMethodField()
    parts_count = serializers.SerializerMethodField()
    
    class Meta:
        model = PartCategory
        fields = [
            'id', 'name', 'description', 'parent', 'is_active',
            'sort_order', 'icon', 'color', 'subcategories_count',
            'parts_count'
        ]
    
    def get_subcategories_count(self, obj):
        return obj.subcategories.filter(is_active=True).count()
    
    def get_parts_count(self, obj):
        return obj.parts.filter(is_active=True).count()


class SupplierSerializer(serializers.ModelSerializer):
    """Serializer for Suppliers."""
    total_purchase_orders = serializers.SerializerMethodField()
    active_pos = serializers.SerializerMethodField()
    
    class Meta:
        model = Supplier
        fields = [
            'id', 'name', 'code', 'contact_person', 'email', 'phone',
            'mobile', 'website', 'address_line1', 'address_line2',
            'city', 'state', 'country', 'postal_code',
            'tax_registration_number', 'payment_terms', 'credit_limit',
            'is_active', 'is_preferred', 'rating', 'notes',
            'total_purchase_orders', 'active_pos', 'created_at'
        ]
        read_only_fields = ['created_at']
    
    def get_total_purchase_orders(self, obj):
        return obj.purchase_orders.count()
    
    def get_active_pos(self, obj):
        return obj.purchase_orders.filter(
            status__in=['sent', 'confirmed', 'partially_received']
        ).count()


class SupplierCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating suppliers."""
    class Meta:
        model = Supplier
        exclude = ['created_at', 'updated_at']


class WarehouseSerializer(serializers.ModelSerializer):
    """Serializer for Warehouses."""
    manager_name = serializers.CharField(
        source='manager.get_full_name',
        read_only=True
    )
    total_parts = serializers.SerializerMethodField()
    total_value = serializers.SerializerMethodField()
    
    class Meta:
        model = Warehouse
        fields = [
            'id', 'name', 'code', 'location_description', 'address',
            'manager', 'manager_name', 'phone', 'is_active', 'is_main',
            'total_parts', 'total_value'
        ]
    
    def get_total_parts(self, obj):
        return obj.stocks.count()
    
    def get_total_value(self, obj):
        """Calculate total inventory value in this warehouse."""
        total = sum(
            stock.quantity_on_hand * stock.part.cost_price
            for stock in obj.stocks.filter(part__is_active=True)
        )
        return round(total, 2)


class StockSerializer(serializers.ModelSerializer):
    """Serializer for Stock levels."""
    part_number = serializers.CharField(source='part.part_number', read_only=True)
    part_name = serializers.CharField(source='part.name', read_only=True)
    warehouse_code = serializers.CharField(source='warehouse.code', read_only=True)
    available_quantity = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True
    )
    
    class Meta:
        model = Stock
        fields = [
            'id', 'part', 'part_number', 'part_name', 'warehouse',
            'warehouse_code', 'quantity_on_hand', 'quantity_reserved',
            'quantity_on_order', 'available_quantity', 'bin_location',
            'last_counted_at', 'last_counted_by'
        ]
        read_only_fields = ['quantity_reserved', 'quantity_on_order']


class PartListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing parts."""
    category_name = serializers.CharField(source='category.name', read_only=True)
    supplier_name = serializers.CharField(
        source='default_supplier.name',
        read_only=True
    )
    total_stock = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True
    )
    is_low_stock = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Part
        fields = [
            'id', 'part_number', 'name', 'category', 'category_name',
            'part_type', 'cost_price', 'selling_price', 'unit_of_measure',
            'total_stock', 'minimum_stock_level', 'is_low_stock',
            'default_supplier', 'supplier_name', 'is_active'
        ]


class PartDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for part with stock info."""
    category_name = serializers.CharField(source='category.name', read_only=True)
    supplier_name = serializers.CharField(
        source='default_supplier.name',
        read_only=True
    )
    total_stock = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True
    )
    is_low_stock = serializers.BooleanField(read_only=True)
    stocks = StockSerializer(many=True, read_only=True)
    
    class Meta:
        model = Part
        fields = [
            'id', 'part_number', 'name', 'description', 'category',
            'category_name', 'barcode', 'sku', 'manufacturer_part_number',
            'part_type', 'cost_price', 'selling_price', 'markup_percentage',
            'unit_of_measure', 'minimum_stock_level', 'reorder_quantity',
            'default_supplier', 'supplier_name', 'compatible_makes',
            'compatible_models', 'is_active', 'is_serialized', 'is_taxable',
            'notes', 'image_url', 'total_stock', 'is_low_stock', 'stocks',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class PartCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating parts."""
    class Meta:
        model = Part
        exclude = ['created_at', 'updated_at']
    
    def validate_part_number(self, value):
        """Ensure part number is unique."""
        if Part.objects.filter(part_number=value).exists():
            raise serializers.ValidationError(
                "Part number already exists."
            )
        return value.upper()


class StockMovementSerializer(serializers.ModelSerializer):
    """Serializer for stock movements."""
    part_number = serializers.CharField(source='part.part_number', read_only=True)
    part_name = serializers.CharField(source='part.name', read_only=True)
    warehouse_code = serializers.CharField(source='warehouse.code', read_only=True)
    performed_by_name = serializers.CharField(
        source='performed_by.get_full_name',
        read_only=True
    )
    job_number = serializers.CharField(
        source='job.job_number',
        read_only=True
    )
    
    class Meta:
        model = StockMovement
        fields = [
            'id', 'part', 'part_number', 'part_name', 'warehouse',
            'warehouse_code', 'movement_type', 'quantity', 'unit_cost',
            'reference_number', 'job', 'job_number', 'purchase_order',
            'notes', 'performed_by', 'performed_by_name', 'performed_at',
            'balance_after'
        ]
        read_only_fields = ['performed_at', 'balance_after']


class StockMovementCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating stock movements."""
    class Meta:
        model = StockMovement
        fields = [
            'part', 'warehouse', 'movement_type', 'quantity',
            'unit_cost', 'reference_number', 'job', 'purchase_order',
            'notes'
        ]
    
    def validate_quantity(self, value):
        """Validate quantity based on movement type."""
        movement_type = self.initial_data.get('movement_type')
        
        # OUT movements should be negative
        if movement_type in ['issue', 'damage'] and value > 0:
            return -abs(value)
        
        # IN movements should be positive
        if movement_type in ['purchase', 'return', 'adjustment'] and value < 0:
            return abs(value)
        
        return value


class PurchaseOrderItemSerializer(serializers.ModelSerializer):
    """Serializer for PO items."""
    part_number = serializers.CharField(source='part.part_number', read_only=True)
    part_name = serializers.CharField(source='part.name', read_only=True)
    quantity_pending = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True
    )
    
    class Meta:
        model = PurchaseOrderItem
        fields = [
            'id', 'part', 'part_number', 'part_name', 'quantity_ordered',
            'quantity_received', 'quantity_pending', 'unit_price',
            'line_total', 'notes'
        ]
        read_only_fields = ['line_total', 'quantity_received']


class PurchaseOrderListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing POs."""
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    items_count = serializers.SerializerMethodField()
    
    class Meta:
        model = PurchaseOrder
        fields = [
            'id', 'po_number', 'supplier', 'supplier_name', 'warehouse',
            'warehouse_name', 'status', 'order_date', 'expected_delivery_date',
            'total_amount', 'items_count', 'created_at'
        ]
    
    def get_items_count(self, obj):
        return obj.items.count()


class PurchaseOrderDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for PO."""
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    created_by_name = serializers.CharField(
        source='created_by.get_full_name',
        read_only=True
    )
    approved_by_name = serializers.CharField(
        source='approved_by.get_full_name',
        read_only=True
    )
    items = PurchaseOrderItemSerializer(many=True, read_only=True)
    
    class Meta:
        model = PurchaseOrder
        fields = [
            'id', 'po_number', 'supplier', 'supplier_name', 'warehouse',
            'warehouse_name', 'status', 'order_date', 'expected_delivery_date',
            'actual_delivery_date', 'subtotal', 'tax_amount', 'shipping_cost',
            'total_amount', 'notes', 'created_by', 'created_by_name',
            'approved_by', 'approved_by_name', 'approved_at', 'items',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'created_at', 'updated_at', 'subtotal', 'total_amount'
        ]


class PurchaseOrderCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating POs."""
    items = PurchaseOrderItemSerializer(many=True)
    
    class Meta:
        model = PurchaseOrder
        fields = [
            'po_number', 'supplier', 'warehouse', 'order_date',
            'expected_delivery_date', 'tax_amount', 'shipping_cost',
            'notes', 'items'
        ]
    
    def create(self, validated_data):
        items_data = validated_data.pop('items')
        po = PurchaseOrder.objects.create(**validated_data)
        
        for item_data in items_data:
            PurchaseOrderItem.objects.create(purchase_order=po, **item_data)
        
        po.calculate_totals()
        return po


class StockAlertSerializer(serializers.ModelSerializer):
    """Serializer for stock alerts."""
    part_number = serializers.CharField(source='part.part_number', read_only=True)
    part_name = serializers.CharField(source='part.name', read_only=True)
    warehouse_name = serializers.CharField(
        source='warehouse.name',
        read_only=True
    )
    
    class Meta:
        model = StockAlert
        fields = [
            'id', 'part', 'part_number', 'part_name', 'warehouse',
            'warehouse_name', 'alert_type', 'current_quantity',
            'minimum_quantity', 'is_resolved', 'resolved_at',
            'created_at'
        ]
        read_only_fields = ['created_at']
