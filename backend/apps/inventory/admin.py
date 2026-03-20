"""
Inventory Admin - Phase 3
"""
from django.contrib import admin
from .models import (
    PartCategory, Supplier, Warehouse, Part, Stock,
    StockMovement, PurchaseOrder, PurchaseOrderItem, StockAlert
)


@admin.register(PartCategory)
class PartCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'parent', 'sort_order', 'is_active']
    list_filter = ['is_active', 'parent']
    search_fields = ['name', 'description']
    ordering = ['sort_order', 'name']


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'contact_person', 'email', 'is_active', 'is_preferred', 'rating']
    list_filter = ['is_active', 'is_preferred', 'payment_terms']
    search_fields = ['code', 'name', 'contact_person', 'email']
    ordering = ['name']


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'manager', 'is_main', 'is_active']
    list_filter = ['is_main', 'is_active']
    search_fields = ['code', 'name', 'location_description']


class StockInline(admin.TabularInline):
    model = Stock
    extra = 0
    fields = ['warehouse', 'quantity_on_hand', 'quantity_reserved', 'bin_location']


@admin.register(Part)
class PartAdmin(admin.ModelAdmin):
    list_display = [
        'part_number', 'name', 'category', 'part_type',
        'cost_price', 'selling_price', 'is_active'
    ]
    list_filter = ['category', 'part_type', 'is_active', 'default_supplier']
    search_fields = ['part_number', 'name', 'barcode', 'sku']
    inlines = [StockInline]
    fieldsets = (
        ('Basic Information', {
            'fields': ('part_number', 'name', 'description', 'category', 'part_type')
        }),
        ('Identification', {
            'fields': ('barcode', 'sku', 'manufacturer_part_number')
        }),
        ('Pricing', {
            'fields': ('cost_price', 'selling_price', 'markup_percentage')
        }),
        ('Stock Control', {
            'fields': ('unit_of_measure', 'minimum_stock_level', 'reorder_quantity')
        }),
        ('Supplier', {
            'fields': ('default_supplier',)
        }),
        ('Status', {
            'fields': ('is_active', 'is_serialized', 'is_taxable')
        }),
        ('Additional', {
            'fields': ('notes', 'image_url')
        }),
    )


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = [
        'part', 'warehouse', 'quantity_on_hand',
        'quantity_reserved', 'quantity_on_order'
    ]
    list_filter = ['warehouse']
    search_fields = ['part__part_number', 'part__name']


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = [
        'performed_at', 'part', 'warehouse', 'movement_type',
        'quantity', 'balance_after', 'performed_by'
    ]
    list_filter = ['movement_type', 'warehouse', 'performed_at']
    search_fields = ['part__part_number', 'reference_number']
    date_hierarchy = 'performed_at'
    ordering = ['-performed_at']


class PurchaseOrderItemInline(admin.TabularInline):
    model = PurchaseOrderItem
    extra = 1
    fields = ['part', 'quantity_ordered', 'quantity_received', 'unit_price', 'line_total']
    readonly_fields = ['line_total']


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = [
        'po_number', 'supplier', 'warehouse', 'status',
        'order_date', 'total_amount'
    ]
    list_filter = ['status', 'warehouse', 'order_date']
    search_fields = ['po_number', 'supplier__name']
    date_hierarchy = 'order_date'
    inlines = [PurchaseOrderItemInline]
    fieldsets = (
        ('PO Information', {
            'fields': ('po_number', 'supplier', 'warehouse', 'status')
        }),
        ('Dates', {
            'fields': ('order_date', 'expected_delivery_date', 'actual_delivery_date')
        }),
        ('Financial', {
            'fields': ('subtotal', 'tax_amount', 'shipping_cost', 'total_amount')
        }),
        ('Approval', {
            'fields': ('created_by', 'approved_by', 'approved_at')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
    )


@admin.register(StockAlert)
class StockAlertAdmin(admin.ModelAdmin):
    list_display = [
        'created_at', 'part', 'warehouse', 'alert_type',
        'current_quantity', 'minimum_quantity', 'is_resolved'
    ]
    list_filter = ['alert_type', 'is_resolved', 'warehouse']
    search_fields = ['part__part_number', 'part__name']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
