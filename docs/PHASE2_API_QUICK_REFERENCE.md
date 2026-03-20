# Phase 2 API Quick Reference - Developer Cheat Sheet

Quick reference for common API workflows. See [PHASE2_API_ENHANCEMENTS.md](./PHASE2_API_ENHANCEMENTS.md) for complete documentation.

---

## 🚗 Job Card Lifecycle (Happy Path)

```bash
# 1. Create Job
POST /api/v1/job-cards/
{
  "customer": 123,
  "vehicle": 456,
  "service_category": "general",
  "priority": "normal"
}
# → Status: pending

# 2. Check-in Vehicle
POST /api/v1/job-cards/789/checkin/
{
  "customer_complaint": "Engine noise",
  "mileage": 45000,
  "fuel_level": "3/4",
  "signature_url": "https://..."
}
# → Status: checked_in

# 3. Start Inspection
POST /api/v1/job-cards/789/start_inspection/
{
  "template_id": 1,  # 36-point template
  "inspection_type": "36-point"
}
# → Status: pre_inspection
# → Creates Inspection with 36 pre-populated checkpoints

# 4. Update Inspection Results (batch)
POST /api/v1/inspections/999/batch_update_results/
{
  "results": [
    {"item_id": 1, "status": "pass"},
    {"item_id": 2, "status": "fail", "requires_attention": true, "estimated_repair_cost": 250}
  ]
}

# 5. Generate Quote from Inspection
POST /api/v1/inspections/999/generate_quote_items/
# → Auto-creates quote items from "requires_attention" items

# 6. Send Quote
POST /api/v1/quotes/888/send_to_customer/
{"method": "whatsapp", "language": "en"}
# → Status: sent (with approval link)

# 7. Approve Quote
POST /api/v1/quotes/888/approve/
{
  "approval_type": "full",
  "approved_by": "customer"
}
# → Job Status: approved
# → Auto-creates invoice with 30% deposit

# 8. Assign to Bay
POST /api/v1/bay-assignments/
{"job": 789, "bay": 3}
# → Checks for conflicts automatically

# 9. Start Work (clock in)
POST /api/v1/job-cards/789/clock_in/
{"technician_id": 15, "entry_type": "work"}

# 10. Complete Work (clock out)
POST /api/v1/job-cards/789/clock_out/
{"technician_id": 15, "notes": "Replaced brake pads"}

# 11. QC Check
POST /api/v1/qc-checks/
{"job": 789, "template": 5}

POST /api/v1/qc-checks/777/start_road_test/
{"starting_mileage": 45050, "notes": "Testing brakes"}

POST /api/v1/qc-checks/777/complete_road_test/
{"ending_mileage": 45065, "notes": "All good"}

POST /api/v1/qc-checks/777/complete/
{"status": "passed", "notes": "Vehicle ready"}
# → Job Status: ready

# 12. Delivery
POST /api/v1/delivery-checklists/666/mark_delivered/
{
  "keys_returned": true,
  "documents_returned": true,
  "vehicle_cleaned": true,
  "customer_signature_url": "https://..."
}
# → Job Status: delivered ✅
```

---

## 🛑 Alternative Flows

### Put Job on Hold
```bash
POST /api/v1/job-cards/789/put_on_hold/
{"reason": "Waiting for customer authorization"}
# → Status: on_hold (stores previous status)

# Resume
POST /api/v1/job-cards/789/resume_job/
{"notes": "Customer approved"}
# → Status: [restored to previous]
```

### Request Parts
```bash
POST /api/v1/job-cards/789/request_parts/
{
  "parts": [
    {"part_number": "BP-123", "description": "Brake pads", "quantity": 2}
  ],
  "notes": "Urgent"
}
# → Status: waiting_parts
```

### Cancel Job
```bash
POST /api/v1/job-cards/789/cancel_job/
{"reason": "Customer changed mind"}
# → Status: cancelled
# → Auto-releases bay
# → Auto-closes time entries
```

---

## 📅 Appointment Workflow

```bash
# 1. Check Available Slots
GET /api/v1/appointments/available_slots/?date=2024-01-20
# → Returns time slots with availability flags

# 2. Book Appointment
POST /api/v1/appointments/
{
  "customer": 123,
  "vehicle": 456,
  "appointment_date": "2024-01-20",
  "appointment_time": "09:00",
  "service_type": 10,
  "description": "Oil change"
}

# 3. Send Reminder (1 day before)
POST /api/v1/appointments/555/send_reminder/
{"method": "whatsapp", "language": "ar"}

# 4. Customer Arrives → Convert to Job
POST /api/v1/appointments/555/convert_to_job/
# → Creates job card
# → Appointment status: completed

# Alternative: No-Show
POST /api/v1/appointments/555/mark_no_show/
# → Increments customer.no_show_count
```

---

## 🏗️ Bay Management (Gantt)

```bash
# Get Bay Availability for Date
GET /api/v1/bays/availability/?date=2024-01-20
# → Array of bays with assignments

# Check Overall Capacity
GET /api/v1/bays/capacity/?days=7
# → Utilization percentage, hours used/available

# Assign Job to Bay (drag-drop)
POST /api/v1/bay-assignments/
{"job": 789, "bay": 3}
# ✅ Success if bay free
# ❌ 400 error if bay occupied

# Reassign to Different Bay (drag-drop)
POST /api/v1/bay-assignments/444/reassign/
{"new_bay_id": 5}
# → Ends old assignment
# → Creates new assignment
# → Checks for conflicts

# Release Bay
POST /api/v1/bay-assignments/444/release/
# → Ends assignment
# → Clears job.assigned_bay
```

---

## ⏱️ Time Tracking & Reports

```bash
# Technician Weekly Summary
GET /api/v1/time-entries/weekly_summary/?technician_id=15
# → Daily breakdown + totals
# → Billable vs non-billable

# Monthly Summary
GET /api/v1/time-entries/monthly_summary/?technician_id=15&month=2024-01
# → Total hours, billable %, breakdown by type

# Efficiency Report (estimated vs actual)
GET /api/v1/time-entries/efficiency_report/?technician_id=15&days=30
# → Per-job efficiency percentages
# → Overall efficiency rating
```

---

## 🔍 Inspection Workflow

```bash
# Start Inspection (auto-populated from template)
POST /api/v1/inspections/
{
  "job": 789,
  "template": 1,  # 36-point template
  "inspection_type": "36-point"
}
# → Creates 36 InspectionResult objects with status: not_checked

# Batch Update Results
POST /api/v1/inspections/999/batch_update_results/
{
  "results": [
    {
      "item_id": 101,
      "status": "pass",
      "notes": "Tires good"
    },
    {
      "item_id": 102,
      "status": "fail",
      "notes": "Brake pads worn",
      "requires_attention": true,
      "estimated_repair_cost": 250.00,
      "priority": "high"
    }
  ]
}

# Upload Photo for Checkpoint
POST /api/v1/inspections/999/upload_photo/
Form Data:
  item_id: 102
  photo: [file]
# → Stores in: inspections/{inspection_id}/{item_id}/{filename}

# Generate Quote Items (auto)
POST /api/v1/inspections/999/generate_quote_items/
# → Creates quote items from all "requires_attention" results

# Complete Inspection
POST /api/v1/inspections/999/complete/
{
  "findings_summary": "Brakes need replacement, tires OK",
  "recommendations": "Replace brake pads and rotors"
}
# → Inspection status: completed
# → job.inspection_completed = True
```

---

## 📊 Dashboard KPIs

```bash
# Today's Metrics
GET /api/v1/dashboard/kpis/?period=today

# This Week
GET /api/v1/dashboard/kpis/?period=week

# This Month
GET /api/v1/dashboard/kpis/?period=month

# Response includes:
# - Job counts by status
# - Bay utilization %
# - Quote approval rates
# - Revenue (invoiced, paid, outstanding)
# - Technician productivity
# - QC pass rates
# - Average turnaround time
```

---

## 📝 Service Line Operations

```bash
# Add Service Line to Job
POST /api/v1/job-cards/789/add_service_line/
{
  "description": "Oil change + filter",
  "line_type": "labor",
  "quantity": 1,
  "unit_price": 80.00,
  "estimated_hours": 0.5
}

# Update Service Line
PATCH /api/v1/job-cards/789/update_service_line/
{
  "line_id": 555,
  "description": "Oil change + air filter",
  "unit_price": 95.00
}

# Remove Service Line
DELETE /api/v1/job-cards/789/remove_service_line/
{"line_id": 555}
```

---

## 🎨 Quality Control

```bash
# Create QC Check
POST /api/v1/qc-checks/
{
  "job": 789,
  "template": 5,
  "inspector": 20
}

# Start Road Test
POST /api/v1/qc-checks/777/start_road_test/
{
  "starting_mileage": 45050,
  "notes": "Testing transmission and brakes"
}

# Complete Road Test
POST /api/v1/qc-checks/777/complete_road_test/
{
  "ending_mileage": 45065,
  "notes": "All systems normal"
}

# Complete QC (pass/fail)
POST /api/v1/qc-checks/777/complete/
{
  "status": "passed",
  "notes": "Vehicle meets quality standards"
}
# → Job status: ready (if passed)
# → Job status: work_completed (if failed, needs rework)
```

---

## 📅 Calendar View

```bash
# Get Week Calendar
GET /api/v1/appointments/calendar/?start_date=2024-01-15&end_date=2024-01-21

# Response:
{
  "2024-01-15": [
    {
      "id": 101,
      "time": "09:00",
      "customer": "John Smith",
      "vehicle": "Toyota Camry",
      "service": "Oil Change",
      "status": "confirmed"
    }
  ]
}
```

---

## 🔔 Common Filters

```bash
# Job Cards
GET /api/v1/job-cards/?status=in_progress
GET /api/v1/job-cards/?priority=high
GET /api/v1/job-cards/?active_only=true
GET /api/v1/job-cards/?search=JOB-2024

# Appointments
GET /api/v1/appointments/?status=confirmed
GET /api/v1/appointments/?appointment_date=2024-01-20
GET /api/v1/appointments/?customer=123

# Time Entries
GET /api/v1/time-entries/?technician=15
GET /api/v1/time-entries/?is_billable=true
GET /api/v1/time-entries/?entry_type=work

# QC Checks
GET /api/v1/qc-checks/?status=in_progress
GET /api/v1/qc-checks/?job=789
```

---

## 🚨 Common Error Responses

```json
// Invalid status transition
{
  "error": "Cannot check in: job must be in pending status."
}

// Bay conflict
{
  "bay": "Bay is already occupied. Currently occupied by job JOB-2024-005"
}

// Missing required field
{
  "error": "Reason is required for putting job on hold."
}

// Not found
{
  "detail": "Not found."
}

// Validation error
{
  "field_name": ["This field is required."]
}
```

---

## 🔐 Authentication

All endpoints require authentication header:

```bash
# JWT Token
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc...

# Session (for admin only)
Cookie: sessionid=abc123...
```

---

## 📦 Bulk Operations

```bash
# Batch Update Inspection Results (up to 360 items)
POST /api/v1/inspections/999/batch_update_results/
{
  "results": [
    // ... array of 360 checkpoint updates
  ]
}

# Mass Service Line Updates (loop on frontend)
for line_id in [1, 2, 3, 4, 5]:
    PATCH /api/v1/job-cards/789/update_service_line/
    {"line_id": line_id, "status": "completed"}
```

---

## 🎯 Pro Tips

1. **Status History:** All job status changes are logged in `job.status_history` JSONField
2. **Conflict Detection:** Bay assignments automatically check for conflicts
3. **Auto-Cleanup:** Canceling a job releases bay and closes time entries
4. **Batch Operations:** Use batch endpoints to reduce API calls
5. **Period Filtering:** Use `?period=week` instead of date ranges for KPIs
6. **Photo Uploads:** Use multipart/form-data for inspection photos
7. **Notifications:** Trigger at workflow checkpoints (quote sent, job ready, etc.)

---

## 📚 Related Docs

- [Complete API Reference](./PHASE2_API_ENHANCEMENTS.md)
- [Implementation Summary](./PHASE2_COMPLETION_SUMMARY.md)
- [Architecture Overview](./ARCHITECTURE.md)

---

**Last Updated:** January 2024  
**Status:** Production Ready ✅
