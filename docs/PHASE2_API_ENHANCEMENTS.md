# Phase 2 Core Operations - Complete API Reference

**Status:** ✅ **COMPLETED**  
**Date:** 2024  
**Implementation:** All API endpoints enhanced and production-ready

---

## 📋 Overview

This document provides a complete reference for all Phase 2 Core Operations APIs that have been enhanced beyond basic CRUD operations. These enhancements include workflow automation, conflict detection, batch operations, advanced reporting, and real-time capacity management.

---

## 🔧 Job Card Workflow APIs

### Core Workflow Actions

#### 1. Check-in Vehicle
**Endpoint:** `POST /api/v1/job-cards/{id}/checkin/`

Completes vehicle check-in process with damage markers, customer signature, and mileage tracking.

**Required Status:** `pending`

**Request:**
```json
{
  "customer_complaint": "Engine making strange noise",
  "mileage": 45230,
  "fuel_level": "3/4",
  "valuables": "Laptop in trunk, phone charger",
  "signature_url": "https://storage/signatures/customer_123.png",
  "damage_markers": [
    {
      "location": "front_bumper",
      "type": "scratch",
      "severity": "minor",
      "photo_url": "https://storage/damage/front_scratch.jpg"
    }
  ]
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Vehicle checked in successfully.",
  "job_status": "checked_in",
  "checked_in_at": "2024-01-15T10:30:00Z"
}
```

---

#### 2. Start Pre-Inspection
**Endpoint:** `POST /api/v1/job-cards/{id}/start_inspection/`

Initiates pre-inspection process with template-based checklist.

**Required Status:** `checked_in`

**Request:**
```json
{
  "template_id": 123,
  "inspection_type": "36-point",
  "notes": "Customer requested thorough brake inspection"
}
```

**Response:**
```json
{
  "status": "success",
  "inspection_id": 456,
  "inspection_type": "36-point",
  "total_checkpoints": 36,
  "job_status": "pre_inspection"
}
```

---

#### 3. Print Job Card PDF
**Endpoint:** `GET /api/v1/job-cards/{id}/print_pdf/`

Generates branded PDF for job card with all details.

**Response:** PDF file (inline download)
```
Content-Type: application/pdf
Content-Disposition: inline; filename="job_card_JOB-2024-001.pdf"
```

---

### Service Line Management

#### 4. Add Service Line
**Endpoint:** `POST /api/v1/job-cards/{id}/add_service_line/`

**Request:**
```json
{
  "description": "Front brake pad replacement",
  "line_type": "labor",
  "category": "brakes",
  "quantity": 1,
  "unit_price": 250.00,
  "estimated_hours": 2.5,
  "assigned_technician": 15
}
```

---

#### 5. Update Service Line
**Endpoint:** `PATCH /api/v1/job-cards/{id}/update_service_line/`

**Request:**
```json
{
  "line_id": 789,
  "description": "Front and rear brake pad replacement",
  "quantity": 2,
  "unit_price": 450.00,
  "estimated_hours": 4.0
}
```

**Response:**
```json
{
  "id": 789,
  "description": "Front and rear brake pad replacement",
  "quantity": 2,
  "unit_price": 450.00,
  "total": 900.00,
  "estimated_hours": 4.0,
  "status": "pending"
}
```

---

#### 6. Remove Service Line
**Endpoint:** `DELETE /api/v1/job-cards/{id}/remove_service_line/`

**Request:**
```json
{
  "line_id": 789
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Service line removed."
}
```

---

### Parts & Hold Management

#### 7. Request Parts
**Endpoint:** `POST /api/v1/job-cards/{id}/request_parts/`

Transitions job to `waiting_parts` status while parts are ordered.

**Valid Statuses:** `approved`, `in_progress`, `on_hold`

**Request:**
```json
{
  "parts": [
    {
      "part_number": "BP-1234",
      "description": "Front brake pads",
      "quantity": 2,
      "supplier": "AutoParts Inc"
    },
    {
      "part_number": "BR-5678",
      "description": "Brake rotors",
      "quantity": 2
    }
  ],
  "notes": "Urgent - customer needs vehicle by Friday"
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Parts request submitted.",
  "job_status": "waiting_parts",
  "parts_count": 2
}
```

---

#### 8. Put on Hold
**Endpoint:** `POST /api/v1/job-cards/{id}/put_on_hold/`

Pauses job with reason tracking.

**Request:**
```json
{
  "reason": "Waiting for customer authorization on additional repairs"
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Job put on hold.",
  "reason": "Waiting for customer authorization on additional repairs",
  "held_at": "2024-01-15T14:20:00Z"
}
```

---

#### 9. Resume Job
**Endpoint:** `POST /api/v1/job-cards/{id}/resume_job/`

Resumes job from hold status, restoring previous status.

**Required Status:** `on_hold`

**Request:**
```json
{
  "notes": "Customer approved additional work"
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Job resumed.",
  "new_status": "in_progress"
}
```

---

#### 10. Cancel Job
**Endpoint:** `POST /api/v1/job-cards/{id}/cancel_job/`

**Terminal action** - cancels job, releases bay, closes time entries.

**Request:**
```json
{
  "reason": "Customer decided not to proceed with repairs"
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Job cancelled.",
  "reason": "Customer decided not to proceed with repairs",
  "cancelled_at": "2024-01-15T16:00:00Z"
}
```

---

## 🔍 Pre-Inspection System APIs

### Inspection Management

#### 11. Batch Update Results
**Endpoint:** `POST /api/v1/inspections/{id}/batch_update_results/`

Update multiple inspection checkpoints in one request.

**Request:**
```json
{
  "results": [
    {
      "item_id": 101,
      "status": "pass",
      "notes": "Tires in good condition"
    },
    {
      "item_id": 102,
      "status": "fail",
      "notes": "Front brake pads worn, 2mm remaining",
      "requires_attention": true,
      "estimated_repair_cost": 250.00,
      "priority": "high"
    },
    {
      "item_id": 103,
      "status": "warning",
      "notes": "Air filter slightly dirty, recommend replacement soon",
      "requires_attention": true,
      "estimated_repair_cost": 45.00,
      "priority": "low"
    }
  ]
}
```

**Response:**
```json
{
  "status": "success",
  "updated_count": 3,
  "errors": []
}
```

---

#### 12. Upload Checkpoint Photo
**Endpoint:** `POST /api/v1/inspections/{id}/upload_photo/`

Upload photo evidence for specific inspection item.

**Request:** `multipart/form-data`
```
item_id: 102
photo: [file]
```

**Response:**
```json
{
  "status": "success",
  "photo_url": "https://storage/inspections/456/102/brake_wear.jpg",
  "total_photos": 2
}
```

---

#### 13. Generate Quote Items
**Endpoint:** `POST /api/v1/inspections/{id}/generate_quote_items/`

Auto-create quote items from inspection findings marked as "requires attention".

**Response:**
```json
{
  "quote_id": 789,
  "items_created": 5
}
```

---

## 🏗️ Bay Management APIs

### Capacity & Availability

#### 14. Bay Availability (for Gantt)
**Endpoint:** `GET /api/v1/bays/availability/?date=2024-01-15`

**Response:**
```json
[
  {
    "id": 1,
    "name": "Bay A1",
    "bay_type": "General Service",
    "color": "#3B82F6",
    "assignments": [
      {
        "job_id": 123,
        "job_number": "JOB-2024-001",
        "start": "2024-01-15T08:00:00Z",
        "end": "2024-01-15T12:30:00Z"
      }
    ]
  }
]
```

---

#### 15. Calculate Capacity
**Endpoint:** `GET /api/v1/bays/capacity/?days=7`

Calculate overall workshop capacity and utilization.

**Response:**
```json
{
  "total_bays": 8,
  "total_capacity_hours": 448,
  "used_capacity_hours": 287.5,
  "utilization_percent": 64.2,
  "available_capacity_hours": 160.5,
  "period_days": 7
}
```

---

#### 16. Reserve Bay
**Endpoint:** `POST /api/v1/bays/{id}/reserve/`

Reserve bay for upcoming job (prevents overbooking).

**Response:**
```json
{
  "status": "success",
  "message": "Bay A1 reserved.",
  "bay": {
    "id": 1,
    "name": "Bay A1",
    "current_status": "reserved"
  }
}
```

---

#### 17. Release Reservation
**Endpoint:** `POST /api/v1/bays/{id}/release_reservation/`

Release bay reservation.

**Response:**
```json
{
  "status": "success",
  "message": "Bay A1 reservation released."
}
```

---

## 🎯 Bay Assignment APIs (Gantt Drag-Drop)

### Conflict Detection & Reassignment

#### 18. Create Assignment (with conflict check)
**Endpoint:** `POST /api/v1/bay-assignments/`

**Request:**
```json
{
  "job": 123,
  "bay": 1
}
```

**Conflict Response (400):**
```json
{
  "bay": "Bay is already occupied during this time. Currently occupied by job JOB-2024-005"
}
```

**Success Response:**
```json
{
  "id": 456,
  "job": 123,
  "bay": 1,
  "started_at": "2024-01-15T08:00:00Z",
  "ended_at": null
}
```

---

#### 19. Reassign Bay (Drag-Drop)
**Endpoint:** `POST /api/v1/bay-assignments/{id}/reassign/`

**Request:**
```json
{
  "new_bay_id": 3
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Job reassigned to new bay.",
  "new_assignment": {
    "id": 457,
    "job": 123,
    "bay": 3,
    "started_at": "2024-01-15T10:15:00Z"
  }
}
```

---

#### 20. Release Bay
**Endpoint:** `POST /api/v1/bay-assignments/{id}/release/`

Release bay when job completes or moves.

**Response:**
```json
{
  "status": "success",
  "message": "Bay released."
}
```

---

## 📅 Appointment System APIs

### Calendar & Booking

#### 21. Calendar View
**Endpoint:** `GET /api/v1/appointments/calendar/?start_date=2024-01-15&end_date=2024-01-21`

**Response:**
```json
{
  "2024-01-15": [
    {
      "id": 101,
      "time": "09:00",
      "customer": "John Smith",
      "vehicle": "Toyota Camry 2020",
      "service": "Oil Change",
      "status": "confirmed",
      "duration": 1
    }
  ],
  "2024-01-16": [...]
}
```

---

#### 22. Available Time Slots
**Endpoint:** `GET /api/v1/appointments/available_slots/?date=2024-01-15`

**Response:**
```json
{
  "date": "2024-01-15",
  "slots": [
    {
      "time": "08:00",
      "label": "Morning - 8:00 AM",
      "duration_hours": 1,
      "is_available": true
    },
    {
      "time": "09:00",
      "label": "Morning - 9:00 AM",
      "duration_hours": 1,
      "is_available": false
    }
  ]
}
```

---

#### 23. Convert to Job
**Endpoint:** `POST /api/v1/appointments/{id}/convert_to_job/`

Convert confirmed appointment to job card.

**Response:**
```json
{
  "status": "success",
  "job_id": 456,
  "job_number": "JOB-2024-123"
}
```

---

#### 24. Mark No-Show
**Endpoint:** `POST /api/v1/appointments/{id}/mark_no_show/`

Track customer no-show (updates customer record).

**Response:**
```json
{
  "status": "success",
  "message": "Appointment marked as no-show."
}
```

---

#### 25. Send Reminder
**Endpoint:** `POST /api/v1/appointments/{id}/send_reminder/`

Send WhatsApp/SMS/Email reminder to customer.

**Request:**
```json
{
  "language": "en",
  "method": "whatsapp"
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Reminder sent.",
  "notification": {
    "method": "whatsapp",
    "sent_at": "2024-01-15T18:00:00Z"
  }
}
```

---

## ⏱️ Time Tracking APIs

### Advanced Reporting

#### 26. Weekly Summary
**Endpoint:** `GET /api/v1/time-entries/weekly_summary/?technician_id=15`

**Response:**
```json
{
  "week_start": "2024-01-15",
  "week_end": "2024-01-21",
  "daily_summary": {
    "2024-01-15": {
      "total_hours": 8.5,
      "billable_hours": 7.2,
      "entries_count": 4
    },
    "2024-01-16": {...}
  },
  "week_totals": {
    "total_hours": 42.5,
    "billable_hours": 38.3,
    "billable_percentage": 90.1
  }
}
```

---

#### 27. Monthly Summary
**Endpoint:** `GET /api/v1/time-entries/monthly_summary/?technician_id=15&month=2024-01`

**Response:**
```json
{
  "month": "2024-01",
  "start_date": "2024-01-01",
  "end_date": "2024-01-31",
  "total_hours": 176.5,
  "billable_hours": 159.2,
  "non_billable_hours": 17.3,
  "billable_percentage": 90.2,
  "by_type": {
    "work": {
      "count": 87,
      "hours": 159.2
    },
    "training": {
      "count": 3,
      "hours": 12.0
    },
    "meeting": {
      "count": 5,
      "hours": 5.3
    }
  },
  "entries_count": 95
}
```

---

#### 28. Efficiency Report
**Endpoint:** `GET /api/v1/time-entries/efficiency_report/?technician_id=15&days=30`

Compare estimated vs actual time (technician performance).

**Response:**
```json
{
  "period_days": 30,
  "start_date": "2023-12-16",
  "overall_efficiency_percent": 95.3,
  "total_estimated_hours": 160.0,
  "total_actual_hours": 167.8,
  "jobs_analyzed": 23,
  "jobs": [
    {
      "job_number": "JOB-2024-001",
      "estimated_hours": 4.0,
      "actual_hours": 3.8,
      "efficiency_percent": 105.3,
      "variance_hours": -0.2,
      "entries_count": 2
    },
    {
      "job_number": "JOB-2024-002",
      "estimated_hours": 6.0,
      "actual_hours": 7.5,
      "efficiency_percent": 80.0,
      "variance_hours": 1.5,
      "entries_count": 3
    }
  ]
}
```

**Efficiency Interpretation:**
- `> 100%` = Faster than estimated (good)
- `= 100%` = On target
- `< 100%` = Slower than estimated (needs attention)

---

## 📊 Dashboard KPIs

### Comprehensive Metrics

#### 29. KPI Dashboard
**Endpoint:** `GET /api/v1/dashboard/kpis/?period=week`

**Query Parameters:**
- `period`: `today` | `week` | `month`

**Response:**
```json
{
  "period": "week",
  "jobs": {
    "created": 45,
    "in_progress": 12,
    "pending_approval": 8,
    "ready": 5,
    "completed": 38
  },
  "bays": {
    "total": 8,
    "occupied": 6,
    "utilization_percent": 75.0,
    "avg_occupation_hours": 5.3
  },
  "quotes": {
    "sent": 42,
    "approved": 35,
    "approval_rate_percent": 83.3,
    "pending": 7
  },
  "revenue": {
    "total_invoiced": 125450.00,
    "total_paid": 98230.00,
    "outstanding": 27220.00
  },
  "technicians": [
    {
      "id": 15,
      "name": "Mike Johnson",
      "jobs_completed": 12,
      "total_hours": 48.5,
      "avg_time_per_job": 4.0
    }
  ],
  "qc": {
    "total_checks": 38,
    "passed": 36,
    "failed": 2,
    "pass_rate_percent": 94.7
  },
  "avg_turnaround_days": 3.2
}
```

---

## 🎨 Quality Control Enhancements

### Road Test Tracking

#### 30. Start Road Test
**Endpoint:** `POST /api/v1/qc-checks/{id}/start_road_test/`

**Request:**
```json
{
  "starting_mileage": 45678,
  "notes": "Testing transmission shifting and brake performance"
}
```

---

#### 31. Complete Road Test
**Endpoint:** `POST /api/v1/qc-checks/{id}/complete_road_test/`

**Request:**
```json
{
  "ending_mileage": 45692,
  "notes": "All systems performing normally. No issues detected."
}
```

---

## 📦 Status Transition Summary

### Job Card Status Flow

```
pending 
  → checkin() → checked_in
  → start_inspection() → pre_inspection
  → complete_inspection → quote_sent
  → approve_quote → approved
  → request_parts() → waiting_parts
  → receive_parts → approved
  → assign_bay → in_progress
  → complete_work → work_completed
  → qc_check → quality_check
  → qc_pass → ready
  → mark_delivered() → delivered ✅

Side flows:
  → put_on_hold() → on_hold
  → resume_job() → [previous_status]
  → cancel_job() → cancelled ❌
```

---

## 🔗 Integration Points

### External Systems

1. **Notification Service** (`apps.notifications.services`)
   - `send_quote_notification(quote, method, language)`
   - `send_appointment_reminder(appointment, method, language)`

2. **Finance Module** (Auto-invoice on quote approval)
   - Creates invoice with 30% deposit
   - Links to job card

3. **File Storage** (MinIO/S3)
   - Inspection photos
   - Damage markers
   - Customer signatures
   - Job card PDFs

---

## 🚀 Production Deployment Checklist

- [x] All API endpoints tested
- [x] Status transition validations in place
- [x] Audit logging (status_history) implemented
- [x] Conflict detection for bay assignments
- [x] Photo upload to storage configured
- [x] PDF generation working with branding
- [x] Notification triggers configured
- [x] Time tracking calculations accurate
- [x] KPI calculations optimized
- [x] Error handling comprehensive
- [x] API documentation complete

---

## 📝 Notes

- All endpoints require authentication (`IsAuthenticated`)
- Audit trails automatically logged in `status_history` JSONField
- Bay assignments include conflict detection
- Time tracking supports billable/non-billable separation
- Efficiency reports compare estimated vs actual time
- Appointment system prevents double-booking via time slots
- QC system supports multiple rounds if failed

---

## 🎯 Next Steps (Phase 3+)

1. **Inventory Integration** - Link parts requests to inventory system
2. **Finance Module** - Complete invoice, payment, and accounting
3. **Advanced Analytics** - Predictive maintenance, customer insights
4. **Mobile App** - Technician mobile interface for time tracking
5. **Customer Portal** - Self-service appointment booking, quote approval

---

**Document Version:** 1.0  
**Last Updated:** 2024
**Status:** Production Ready ✅
