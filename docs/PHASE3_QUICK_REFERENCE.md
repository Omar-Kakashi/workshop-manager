# Phase 3: Inventory API - Quick Reference

**Complete endpoints for parts, stock, suppliers, warehouses, purchase orders**

---

## 📦 Parts

```bash
# List/Search
GET /api/v1/inventory/parts/
GET /api/v1/inventory/parts/?category=5
GET /api/v1/inventory/parts/?low_stock=true
GET /api/v1/inventory/parts/?search=brake

# Create
POST /api/v1/inventory/parts/
{
  "part_number": "BP-1234",
  "name": "Brake Pads - Front",
  "category": 5,
  "cost_price": 25.00,
  "markup_percentage": 100,
  "minimum_stock_level": 10
}

# Stock History
GET /api/v1/inventory/parts/{id}/stock_history/?days=30

# Adjust Price
POST /api/v1/inventory/parts/{id}/adjust_price/
{"cost_price": 26.50, "markup_percentage": 95}

# Set Reorder
POST /api/v1/inventory/parts/{id}/set_reorder_point/
{"minimum_stock_level": 15, "reorder_quantity": 30}

# Reports
GET /api/v1/inventory/parts/low_stock_report/
GET /api/v1/inventory/parts/price_analysis/
```

---

## 📊 Stock

```bash
# List
GET /api/v1/inventory/stock/
GET /api/v1/inventory/stock/?part=123
GET /api/v1/inventory/stock/?warehouse=1

# Adjust (Stock Take)
POST /api/v1/inventory/stock/{id}/adjust/
{"new_quantity": 50, "reason": "Physical count"}

# Reserve for Job
POST /api/v1/inventory/stock/{id}/reserve/
{"quantity": 2, "job_id": 789}
```

---

## 📋 Stock Movements

```bash
# List
GET /api/v1/inventory/movements/
GET /api/v1/inventory/movements/?movement_type=issue
GET /api/v1/inventory/movements/?job=789

# Issue to Job
POST /api/v1/inventory/movements/issue_to_job/
{
  "part_id": 123,
  "warehouse_id": 1,
  "job_id": 789,
  "quantity": 2
}

# Daily Summary
GET /api/v1/inventory/movements/daily_summary/?date=2026-02-01
```

---

## 🏢 Suppliers

```bash
# List
GET /api/v1/inventory/suppliers/
GET /api/v1/inventory/suppliers/?is_preferred=true

# Create
POST /api/v1/inventory/suppliers/
{
  "code": "SUP-001",
  "name": "AutoParts LLC",
  "email": "contact@autoparts.com",
  "payment_terms": "net30",
  "credit_limit": 50000.00
}

# Supplier's Parts
GET /api/v1/inventory/suppliers/{id}/parts/

# Supplier's POs
GET /api/v1/inventory/suppliers/{id}/purchase_orders/
```

---

## 🏭 Warehouses

```bash
# List
GET /api/v1/inventory/warehouses/

# Inventory by Category
GET /api/v1/inventory/warehouses/{id}/inventory/

# Low Stock in Warehouse
GET /api/v1/inventory/warehouses/{id}/low_stock/
```

---

## 📄 Purchase Orders

```bash
# List
GET /api/v1/inventory/purchase-orders/
GET /api/v1/inventory/purchase-orders/?status=sent
GET /api/v1/inventory/purchase-orders/?supplier=3

# Create
POST /api/v1/inventory/purchase-orders/
{
  "po_number": "PO-2026-001",
  "supplier": 3,
  "warehouse": 1,
  "expected_delivery_date": "2026-02-05",
  "items": [
    {"part": 123, "quantity_ordered": 20, "unit_price": 25.00}
  ]
}

# Send to Supplier (draft → sent)
POST /api/v1/inventory/purchase-orders/{id}/send_to_supplier/

# Receive Items
POST /api/v1/inventory/purchase-orders/{id}/receive_items/
{
  "items": [
    {"item_id": 456, "quantity_received": 20}
  ]
}

# Cancel
POST /api/v1/inventory/purchase-orders/{id}/cancel/
```

---

## 🔔 Alerts

```bash
# Active Alerts
GET /api/v1/inventory/alerts/active/

# Resolve
POST /api/v1/inventory/alerts/{id}/resolve/

# Generate Alerts
POST /api/v1/inventory/alerts/generate_alerts/
```

---

## 🔧 Job Card Integration

```bash
# Get Parts Needed
GET /api/v1/job-cards/{id}/parts_needed/

# Reserve Parts
POST /api/v1/job-cards/{id}/reserve_parts/
{
  "warehouse_id": 1,
  "parts": [{"part_id": 123, "quantity": 2}]
}

# Issue Parts to Job
POST /api/v1/job-cards/{id}/issue_reserved_parts/
{
  "warehouse_id": 1,
  "parts": [{"part_id": 123, "quantity": 2}]
}
```

---

## 🎯 Common Workflows

### Complete Job Parts Flow
```bash
# 1. Check parts needed
GET /api/v1/job-cards/789/parts_needed/

# 2. Reserve parts
POST /api/v1/job-cards/789/reserve_parts/
{"warehouse_id": 1, "parts": [{"part_id": 123, "quantity": 2}]}

# 3. Issue to job
POST /api/v1/job-cards/789/issue_reserved_parts/
{"warehouse_id": 1, "parts": [{"part_id": 123, "quantity": 2}]}

# 4. View movements
GET /api/v1/inventory/movements/?job=789
```

---

### PO to Stock Flow
```bash
# 1. Create PO
POST /api/v1/inventory/purchase-orders/
{"po_number": "PO-001", "supplier": 3, "items": [...]}

# 2. Send to supplier
POST /api/v1/inventory/purchase-orders/1/send_to_supplier/

# 3. Receive items
POST /api/v1/inventory/purchase-orders/1/receive_items/
{"items": [{"item_id": 456, "quantity_received": 20}]}
```

---

### Low Stock to PO Flow
```bash
# 1. Check low stock
GET /api/v1/inventory/parts/low_stock_report/

# 2. Create PO for low stock parts
POST /api/v1/inventory/purchase-orders/
{
  "items": [
    {"part": 123, "quantity_ordered": 30, "unit_price": 25.00}
  ]
}

# 3. Resolve alert
POST /api/v1/inventory/alerts/1/resolve/
```

---

## 📊 Movement Types

| Type | Direction | Usage |
|------|-----------|-------|
| `purchase` | IN (+) | Receiving from PO |
| `issue` | OUT (-) | Issuing to job |
| `return` | IN (+) | Job returned parts |
| `adjustment` | +/- | Stock take correction |
| `transfer` | +/- | Between warehouses |
| `damage` | OUT (-) | Damaged/lost parts |

---

## 💰 Payment Terms

- `cod` - Cash on Delivery
- `net7` - Net 7 days
- `net15` - Net 15 days
- `net30` - Net 30 days
- `net60` - Net 60 days

---

## 📏 Units of Measure

- `piece` - Individual items
- `set` - Sets (e.g., brake pad sets)
- `liter` - Fluids
- `kilogram` - By weight
- `meter` - By length
- `box` - Boxed items
- `roll` - Rolled items

---

## 🎨 Part Types

- `part` - Physical parts
- `fluid` - Oils, coolants
- `accessory` - Add-ons
- `consumable` - Single-use items
- `service` - Service items

---

## 🔄 PO Status Flow

```
draft → sent → confirmed → partially_received → received
  ↓                                               
cancelled
```

---

## ⚡ Quick Tips

**Stock Available = on_hand - reserved**
- `quantity_on_hand`: Physical stock
- `quantity_reserved`: Reserved for jobs
- `quantity_on_order`: In incoming POs

**Auto-Calculations:**
- Selling price = cost_price × (1 + markup_percentage/100)
- Available = on_hand - reserved
- PO total = subtotal + tax + shipping

**Low Stock Triggers:**
- Alert generated when: current_quantity < minimum_stock_level
- Reorder suggestion: reorder_quantity
- Auto-resolution when stock replenished

**Reservations:**
- Reserve before issuing
- Auto-release on job cancellation
- Prevent overselling

---

**Document Version:** 1.0  
**Last Updated:** February 2026
