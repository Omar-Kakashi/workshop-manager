"""
Inventory Models - Phase 3
Complete parts, stock, and supplier management system.
"""
from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator
from decimal import Decimal


class PartCategory(models.Model):
    """Categories for organizing parts (e.g., Engine, Brakes, Electrical)."""
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    parent = models.ForeignKey(
        'self', 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        related_name='subcategories'
    )
    is_active = models.BooleanField(default=True)
    sort_order = models.IntegerField(default=0)
    
    # Icon/color for UI
    icon = models.CharField(max_length=50, blank=True)
    color = models.CharField(max_length=7, default='#6B7280')  # Hex color
    
    class Meta:
        db_table = 'inventory_part_category'
        verbose_name_plural = 'Part Categories'
        ordering = ['sort_order', 'name']
    
    def __str__(self):
        return self.name


class Supplier(models.Model):
    """Suppliers/vendors for purchasing parts."""
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=50, unique=True)  # Supplier code
    
    # Contact info
    contact_person = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    mobile = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)
    
    # Address
    address_line1 = models.CharField(max_length=200, blank=True)
    address_line2 = models.CharField(max_length=200, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default='UAE')
    postal_code = models.CharField(max_length=20, blank=True)
    
    # Business info
    tax_registration_number = models.CharField(max_length=50, blank=True)
    payment_terms = models.CharField(
        max_length=20,
        choices=[
            ('cod', 'Cash on Delivery'),
            ('net7', 'Net 7 Days'),
            ('net15', 'Net 15 Days'),
            ('net30', 'Net 30 Days'),
            ('net60', 'Net 60 Days'),
        ],
        default='net30'
    )
    credit_limit = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        default=0,
        validators=[MinValueValidator(Decimal('0'))]
    )
    
    # Status & rating
    is_active = models.BooleanField(default=True)
    is_preferred = models.BooleanField(default=False)
    rating = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text='Supplier rating 0-5'
    )
    
    # Metadata
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'inventory_supplier'
        ordering = ['name']
    
    def __str__(self):
        return f"{self.code} - {self.name}"


class Warehouse(models.Model):
    """Physical locations where parts are stored."""
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    
    # Location
    location_description = models.CharField(max_length=200, blank=True)
    address = models.TextField(blank=True)
    
    # Contact
    manager = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='managed_warehouses'
    )
    phone = models.CharField(max_length=20, blank=True)
    
    # Settings
    is_active = models.BooleanField(default=True)
    is_main = models.BooleanField(default=False)  # Main/primary warehouse
    
    class Meta:
        db_table = 'inventory_warehouse'
        ordering = ['-is_main', 'name']
    
    def __str__(self):
        return f"{self.code} - {self.name}"


class Part(models.Model):
    """Parts/products in inventory."""
    # Basic info
    part_number = models.CharField(max_length=100, unique=True, db_index=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.ForeignKey(
        PartCategory,
        on_delete=models.PROTECT,
        related_name='parts'
    )
    
    # Alternate identifiers
    barcode = models.CharField(max_length=100, blank=True, db_index=True)
    sku = models.CharField(max_length=100, blank=True)
    manufacturer_part_number = models.CharField(max_length=100, blank=True)
    
    # Classification
    part_type = models.CharField(
        max_length=20,
        choices=[
            ('part', 'Part'),
            ('fluid', 'Fluid/Lubricant'),
            ('accessory', 'Accessory'),
            ('consumable', 'Consumable'),
            ('service', 'Service Item'),
        ],
        default='part'
    )
    
    # Pricing
    cost_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(Decimal('0'))],
        help_text='Purchase cost per unit'
    )
    selling_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(Decimal('0'))],
        help_text='Retail selling price'
    )
    markup_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        help_text='Markup % over cost'
    )
    
    # Stock info
    unit_of_measure = models.CharField(
        max_length=20,
        choices=[
            ('piece', 'Piece'),
            ('liter', 'Liter'),
            ('kilogram', 'Kilogram'),
            ('meter', 'Meter'),
            ('set', 'Set'),
            ('pair', 'Pair'),
            ('box', 'Box'),
        ],
        default='piece'
    )
    minimum_stock_level = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text='Reorder point'
    )
    reorder_quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text='Quantity to order when below minimum'
    )
    
    # Supplier
    default_supplier = models.ForeignKey(
        Supplier,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='parts'
    )
    
    # Vehicle compatibility (optional - for filtering)
    compatible_makes = models.JSONField(
        default=list,
        blank=True,
        help_text='List of compatible vehicle makes'
    )
    compatible_models = models.JSONField(
        default=list,
        blank=True,
        help_text='List of compatible vehicle models'
    )
    
    # Status
    is_active = models.BooleanField(default=True)
    is_serialized = models.BooleanField(
        default=False,
        help_text='Track individual serial numbers'
    )
    is_taxable = models.BooleanField(default=True)
    
    # Metadata
    notes = models.TextField(blank=True)
    image_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'inventory_part'
        ordering = ['part_number']
        indexes = [
            models.Index(fields=['part_number']),
            models.Index(fields=['barcode']),
            models.Index(fields=['category', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.part_number} - {self.name}"
    
    @property
    def total_stock(self):
        """Get total stock across all warehouses."""
        return self.stocks.aggregate(
            total=models.Sum('quantity_on_hand')
        )['total'] or 0
    
    @property
    def is_low_stock(self):
        """Check if part is below minimum stock level."""
        return self.total_stock < self.minimum_stock_level
    
    def calculate_selling_price(self):
        """Auto-calculate selling price based on cost + markup."""
        if self.cost_price and self.markup_percentage:
            return self.cost_price * (1 + self.markup_percentage / 100)
        return self.selling_price


class Stock(models.Model):
    """Stock levels per warehouse."""
    part = models.ForeignKey(
        Part,
        on_delete=models.CASCADE,
        related_name='stocks'
    )
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.CASCADE,
        related_name='stocks'
    )
    
    # Quantities
    quantity_on_hand = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text='Physical stock available'
    )
    quantity_reserved = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text='Reserved for jobs but not yet issued'
    )
    quantity_on_order = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text='Ordered from suppliers but not received'
    )
    
    # Location within warehouse
    bin_location = models.CharField(
        max_length=50,
        blank=True,
        help_text='Shelf/bin location code'
    )
    
    # Last updated
    last_counted_at = models.DateTimeField(null=True, blank=True)
    last_counted_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    
    class Meta:
        db_table = 'inventory_stock'
        unique_together = [('part', 'warehouse')]
        ordering = ['warehouse', 'part']
    
    def __str__(self):
        return f"{self.part.part_number} @ {self.warehouse.code}: {self.quantity_on_hand}"
    
    @property
    def available_quantity(self):
        """Quantity available for use (on_hand - reserved)."""
        return self.quantity_on_hand - self.quantity_reserved


class StockMovement(models.Model):
    """Track all stock movements (in, out, adjustments)."""
    part = models.ForeignKey(
        Part,
        on_delete=models.CASCADE,
        related_name='movements'
    )
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.CASCADE,
        related_name='movements'
    )
    
    # Movement details
    movement_type = models.CharField(
        max_length=20,
        choices=[
            ('purchase', 'Purchase Receipt'),
            ('issue', 'Issue to Job'),
            ('return', 'Return from Job'),
            ('adjustment', 'Stock Adjustment'),
            ('transfer', 'Warehouse Transfer'),
            ('damage', 'Damaged/Scrapped'),
        ],
        db_index=True
    )
    
    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text='Positive for IN, negative for OUT'
    )
    
    unit_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text='Cost per unit at time of movement'
    )
    
    # References
    reference_number = models.CharField(max_length=100, blank=True)
    job = models.ForeignKey(
        'operations.JobCard',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='part_movements'
    )
    purchase_order = models.ForeignKey(
        'PurchaseOrder',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='movements'
    )
    
    # Metadata
    notes = models.TextField(blank=True)
    performed_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True
    )
    performed_at = models.DateTimeField(default=timezone.now)
    
    # Stock levels after this movement (snapshot)
    balance_after = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text='Stock balance after this movement'
    )
    
    class Meta:
        db_table = 'inventory_stock_movement'
        ordering = ['-performed_at']
        indexes = [
            models.Index(fields=['part', '-performed_at']),
            models.Index(fields=['warehouse', '-performed_at']),
            models.Index(fields=['movement_type', '-performed_at']),
        ]
    
    def __str__(self):
        return f"{self.movement_type} - {self.part.part_number}: {self.quantity}"


class PurchaseOrder(models.Model):
    """Purchase orders to suppliers."""
    # PO identification
    po_number = models.CharField(max_length=50, unique=True, db_index=True)
    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.PROTECT,
        related_name='purchase_orders'
    )
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.PROTECT,
        related_name='purchase_orders',
        help_text='Destination warehouse'
    )
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=[
            ('draft', 'Draft'),
            ('sent', 'Sent to Supplier'),
            ('confirmed', 'Confirmed by Supplier'),
            ('partially_received', 'Partially Received'),
            ('received', 'Fully Received'),
            ('cancelled', 'Cancelled'),
        ],
        default='draft',
        db_index=True
    )
    
    # Dates
    order_date = models.DateField(default=timezone.now)
    expected_delivery_date = models.DateField(null=True, blank=True)
    actual_delivery_date = models.DateField(null=True, blank=True)
    
    # Financial
    subtotal = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    tax_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    shipping_cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    total_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    
    # Metadata
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_purchase_orders'
    )
    approved_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_purchase_orders'
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'inventory_purchase_order'
        ordering = ['-order_date', '-po_number']
        indexes = [
            models.Index(fields=['po_number']),
            models.Index(fields=['supplier', 'status']),
            models.Index(fields=['-order_date']),
        ]
    
    def __str__(self):
        return f"{self.po_number} - {self.supplier.name}"
    
    def calculate_totals(self):
        """Calculate PO totals from line items."""
        lines = self.items.all()
        self.subtotal = sum(
            line.quantity_ordered * line.unit_price for line in lines
        )
        self.total_amount = self.subtotal + self.tax_amount + self.shipping_cost
        self.save(update_fields=['subtotal', 'total_amount'])


class PurchaseOrderItem(models.Model):
    """Line items in a purchase order."""
    purchase_order = models.ForeignKey(
        PurchaseOrder,
        on_delete=models.CASCADE,
        related_name='items'
    )
    part = models.ForeignKey(
        Part,
        on_delete=models.PROTECT,
        related_name='po_items'
    )
    
    # Quantities
    quantity_ordered = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    quantity_received = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )
    
    # Pricing
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0'))]
    )
    line_total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    
    # Metadata
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'inventory_purchase_order_item'
        ordering = ['id']
    
    def __str__(self):
        return f"{self.purchase_order.po_number} - {self.part.part_number}"
    
    @property
    def quantity_pending(self):
        """Quantity still pending receipt."""
        return self.quantity_ordered - self.quantity_received
    
    def save(self, *args, **kwargs):
        # Auto-calculate line total
        self.line_total = self.quantity_ordered * self.unit_price
        super().save(*args, **kwargs)


class StockAlert(models.Model):
    """Low stock alerts and notifications."""
    part = models.ForeignKey(
        Part,
        on_delete=models.CASCADE,
        related_name='alerts'
    )
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    
    alert_type = models.CharField(
        max_length=20,
        choices=[
            ('low_stock', 'Low Stock'),
            ('out_of_stock', 'Out of Stock'),
            ('overstock', 'Overstock'),
        ],
        default='low_stock'
    )
    
    current_quantity = models.DecimalField(max_digits=10, decimal_places=2)
    minimum_quantity = models.DecimalField(max_digits=10, decimal_places=2)
    
    is_resolved = models.BooleanField(default=False)
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'inventory_stock_alert'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['is_resolved', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.alert_type} - {self.part.part_number}"
