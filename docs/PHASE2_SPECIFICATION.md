# Phase 2: Core Operations - Complete Specification

## 🎯 Overview
Phase 2 implements the core workshop operations including customer management, vehicle management, job cards, inspections, quotes, scheduling, and quality control.

---

## 📋 Confirmed Requirements

### Job Card System
- **Format:** `JC-YYYY-NNNNN`
- **Structure:** Single job card for multi-department work
- **Workflow:** Sequential (no parallel tasks)
- **Statuses:**
  ```
  pending → checked_in → pre_inspection → quote_sent → 
  waiting_approval → approved → parts_ordering → in_progress → 
  work_completed → quality_check → ready → delivered
  
  Additional: on_hold, waiting_parts, cancelled
  ```

### Vehicle Check-in Captures
- Customer complaint (their words)
- Technician diagnosis (professional finding)
- Promised date vs actual completion
- Current mileage at check-in
- Fuel level record
- Valuables declaration
- Digital signature/agreement
- **5-View SVG damage marker** (Front, Back, Left, Right, Top) with photo attachment

### Pre-Inspection System
- Default ON, toggle OFF per job
- **3 Checklist Types:**
  1. 36-point quick health check
  2. 360-point comprehensive check
  3. Custom workshop lists (user-named)
- Photo/video capture per checkpoint
- Auto-generate quote items from findings

### Quote System
- **Format:** `QT-YYYY-NNNNN`
- **Statuses:** draft → sent → approved / rejected / expired
- **Line Item Types:** Labor, Parts, Sublet
- **Pricing Mix:** Flat rate + Hourly + Parts markup (can combine in same quote)
- Customer approval via WhatsApp/SMS link
- Partial approval (per line item)
- Supplementary quotes for hidden damage
- Revision history tracking

### Supplementary Quote Flow
1. Tech reports hidden damage with photos
2. Work pauses on affected area
3. Advisor creates supplementary quote
4. Customer can approve/reject independently
5. Track original vs supplementary items

### Bay Management
- Custom bay types per workshop (Lift, Paint Booth, Body Bay, etc.)
- Bay capabilities/specializations
- Track availability, occupation time
- Out-of-service status with reason

### Job Assignment & Gantt Dashboard
- Drag-drop job assignment
- Assign technician(s) to job/tasks
- Assign bay to job
- Technician timeline view
- Bay timeline view
- Pending jobs queue
- Real-time availability

### Time Tracking
- Job open/close timestamps
- Bay occupation time (no pause - vehicle occupies until exit)
- Tech time per job (with pause for waiting)
- Entry types: work, wait, break

### Quality Control
- Permission-based QC roles
- Multiple rounds if failed
- Failure returns to same technician
- Road test option
- Final delivery checklist
- Photos at QC
- Digital sign-off

### Parts Flow (Basic)
- Tech/Engineer requests parts
- Goes to Purchaser/Advisor for pricing
- Issue to job
- Return unused with reason
- Track cost vs selling

### Appointments
- Time slot based
- No overbooking
- Reminders via notifications

### Invoice (Basic)
- Split: Insurance + Customer portions
- Corporate accounts
- Multiple payment methods
- Payment status tracking

### KPIs
**Per Technician:**
- Jobs completed (daily/weekly/monthly)
- Average time per job type
- Efficiency (estimated vs actual)
- QC pass rate
- Rework rate

**Workshop-wide:**
- Bay utilization
- Average job turnaround
- Daily revenue
- Jobs in progress
- Pending approvals

### Printouts & Branding
- Job card print with branding
- Quote PDF with branding
- All printouts branded per workshop

### Notifications (English + Arabic)
- Vehicle checked in
- Quote ready
- Quote approved, work started
- Supplementary quote needed
- On hold (waiting parts/approval)
- Ready for pickup

---

## 🗄️ Database Schema

### Customers Module
```python
# customers_customer
- id (UUID)
- customer_number (unique, auto-generated)
- customer_type (individual/company)
- first_name, last_name
- email (optional)
- phone (required), phone_secondary
- company_name, tax_id (for companies)
- address, city, country
- notes
- created_by, created_at, updated_at

# customers_customer_note
- id, customer_id (FK)
- note_text, note_type
- created_by, created_at
```

### Vehicles Module
```python
# vehicles_vehicle
- id (UUID)
- customer_id (FK)
- make, model, year
- vin, license_plate (unique per tenant)
- color, engine_type, transmission, fuel_type
- current_mileage
- insurance_company, insurance_expiry
- notes
- created_at, updated_at

# vehicles_vehicle_photo
- id, vehicle_id (FK)
- photo_url, photo_type (general/damage/document)
- description
- uploaded_by, uploaded_at

# vehicles_damage_marker
- id, vehicle_id (FK)
- view_type (front/back/left/right/top)
- x_position, y_position (percentage 0-100)
- description
- severity (minor/moderate/severe)
- photos (JSON array of URLs)
- marked_by, marked_at
- job_id (FK nullable - linked to specific job)
```

### Operations Module - Bays
```python
# operations_bay_type
- id, name, description
- icon, color
- is_active

# operations_bay
- id, name, code
- bay_type_id (FK)
- capabilities (JSON array)
- is_active, is_available
- out_of_service_reason
- sequence_order
```

### Operations Module - Job Cards
```python
# operations_job_card
- id (UUID)
- job_number (unique, JC-YYYY-NNNNN)
- vehicle_id (FK), customer_id (FK)
- status, priority (low/medium/high/urgent)
- department (receipt/workshop/qc)
- service_category_id (FK)
- customer_complaint (text)
- technician_diagnosis (text)
- mileage_in, fuel_level_in
- valuables_declaration (text)
- customer_signature (base64/URL)
- estimated_hours, actual_hours
- estimated_completion, promised_date, actual_completion
- assigned_bay_id (FK nullable)
- reception_by (FK), advisor_id (FK)
- requires_road_test (bool)
- skip_inspection (bool, default False)
- created_by, created_at, updated_at

# operations_job_service_line
- id, job_id (FK)
- service_type_id (FK)
- description
- status (pending/in_progress/completed)
- assigned_technician_id (FK nullable)
- estimated_hours, actual_hours
- labor_rate_type (flat/hourly)
- labor_rate, labor_total
- sequence_order

# operations_job_status_history
- id, job_id (FK)
- from_status, to_status
- changed_by (FK)
- notes
- changed_at
```

### Operations Module - Inspections
```python
# operations_inspection_template
- id, name, description
- template_type (quick_36/comprehensive_360/custom)
- is_default, is_active
- created_by, created_at

# operations_inspection_category
- id, template_id (FK)
- name, sequence_order

# operations_inspection_item
- id, category_id (FK)
- name, description
- item_type (check/measure/photo)
- is_required
- sequence_order

# operations_inspection
- id, job_id (FK)
- template_id (FK)
- inspection_type (pre/post/qc)
- inspector_id (FK)
- status (pending/in_progress/completed)
- started_at, completed_at
- notes

# operations_inspection_result
- id, inspection_id (FK)
- item_id (FK)
- result (ok/attention/urgent/na)
- notes
- measured_value (for measurements)

# operations_inspection_photo
- id, inspection_id (FK)
- item_id (FK nullable)
- photo_url
- description
- uploaded_at
```

### Operations Module - Quotes
```python
# operations_quote
- id (UUID)
- quote_number (unique, QT-YYYY-NNNNN)
- job_id (FK)
- status (draft/sent/approved/rejected/expired/revised)
- is_supplementary (bool)
- parent_quote_id (FK nullable, for revisions)
- subtotal, tax_rate, tax_amount
- discount_type (percentage/fixed), discount_value, discount_amount
- total
- valid_until
- approval_token (UUID for customer link)
- sent_at, approved_at, rejected_at
- approved_by (FK nullable), rejection_reason
- customer_notes
- internal_notes
- created_by, created_at, updated_at

# operations_quote_item
- id, quote_id (FK)
- item_type (labor/part/sublet)
- service_line_id (FK nullable)
- part_id (FK nullable)
- description
- quantity, unit_price, total
- cost_price (for margin calculation)
- is_approved (for partial approval)
- is_from_inspection (bool)
- technician_notes
- sequence_order

# operations_quote_approval_log
- id, quote_id (FK)
- action (sent/viewed/approved/rejected/partial)
- items_approved (JSON array of item IDs)
- ip_address, user_agent
- notes
- created_at
```

### Operations Module - Assignments & Time
```python
# operations_job_assignment
- id, job_id (FK)
- technician_id (FK)
- service_line_id (FK nullable)
- assigned_by (FK)
- assigned_at
- started_at, completed_at
- estimated_hours, actual_hours
- status (assigned/in_progress/completed/paused)
- notes

# operations_bay_assignment
- id, job_id (FK)
- bay_id (FK)
- assigned_by (FK)
- started_at, ended_at
- status (scheduled/active/completed)

# operations_time_entry
- id, job_id (FK)
- technician_id (FK)
- assignment_id (FK nullable)
- entry_type (work/wait_parts/wait_approval/break)
- clock_in, clock_out
- duration_minutes
- notes
- is_billable
```

### Operations Module - Quality Control
```python
# operations_qc_template
- id, name, description
- includes_road_test (bool)
- is_default, is_active

# operations_qc_item
- id, template_id (FK)
- category, name
- description
- sequence_order

# operations_qc_check
- id, job_id (FK)
- template_id (FK)
- inspector_id (FK)
- round_number (1, 2, 3...)
- status (pending/passed/failed)
- road_test_done (bool)
- road_test_notes
- failure_reason
- started_at, completed_at

# operations_qc_item_result
- id, qc_check_id (FK)
- item_id (FK)
- result (pass/fail/na)
- notes
- photo_url

# operations_delivery_checklist
- id, job_id (FK)
- car_washed (bool)
- interior_cleaned (bool)
- keys_returned (bool)
- documents_ready (bool)
- customer_belongings_checked (bool)
- final_mileage
- completed_by, completed_at
- customer_signature
```

### Operations Module - Services
```python
# operations_service_category
- id, name, name_ar
- description
- icon, color
- is_active, sequence_order

# operations_service_type
- id, category_id (FK)
- name, name_ar
- description
- default_hours
- default_rate_type (flat/hourly)
- default_rate
- requires_inspection (bool)
- is_active, sequence_order
```

### Operations Module - Appointments
```python
# operations_time_slot
- id, day_of_week (0-6)
- start_time, end_time
- max_appointments
- is_active

# operations_appointment
- id, customer_id (FK)
- vehicle_id (FK nullable)
- service_category_id (FK)
- appointment_date, time_slot_id (FK)
- status (scheduled/confirmed/arrived/cancelled/no_show)
- customer_notes
- reminder_sent (bool)
- created_by, created_at
```

### Basic Inventory (for Phase 2)
```python
# inventory_part_request
- id, job_id (FK)
- service_line_id (FK nullable)
- requested_by (FK)
- part_name, part_number
- quantity_requested
- urgency (normal/urgent)
- status (pending/approved/ordered/received/cancelled)
- notes
- created_at

# inventory_part_issue
- id, job_id (FK)
- request_id (FK nullable)
- part_id (FK nullable)
- part_name, part_number
- quantity_issued
- cost_price, selling_price
- issued_by (FK)
- issued_at

# inventory_part_return
- id, issue_id (FK)
- quantity_returned
- return_reason
- returned_by (FK)
- returned_at
```

---

## 📊 36-Point Quick Health Check

### Engine Bay (6 points)
1. Engine oil level and condition
2. Coolant level and condition
3. Brake fluid level
4. Power steering fluid
5. Washer fluid level
6. Battery condition and terminals

### Under Vehicle (6 points)
7. Oil leaks
8. Coolant leaks
9. Transmission leaks
10. Exhaust system condition
11. Suspension components
12. CV boots and joints

### Brakes (4 points)
13. Front brake pads wear
14. Rear brake pads/shoes wear
15. Brake discs/rotors condition
16. Brake lines and hoses

### Tires & Wheels (4 points)
17. Tire tread depth (all 4)
18. Tire pressure
19. Tire condition (cracks, bulges)
20. Wheel condition

### Exterior Lights (6 points)
21. Headlights (low/high beam)
22. Tail lights
23. Brake lights
24. Turn signals (all)
25. Hazard lights
26. Reverse lights

### Interior (5 points)
27. Horn function
28. Wipers and washers
29. AC/Heater operation
30. All warning lights check
31. Seat belts function

### Belts & Hoses (5 points)
32. Serpentine belt condition
33. Timing belt (if visible/applicable)
34. Radiator hoses
35. Heater hoses
36. Air filter condition

---

## 🎨 Gantt Dashboard Specification

```
┌─────────────────────────────────────────────────────────────────────┐
│  📅 January 26, 2026           ◀ ▶    [Day] [Week] [Month] Filter ▼ │
├─────────────────────────────────────────────────────────────────────┤
│ BAYS              │ 8AM    10AM    12PM    2PM     4PM     6PM     │
├───────────────────┼─────────────────────────────────────────────────┤
│ 🔧 Lift 1         │ ████ JC-001 ████│░░░ FREE ░░░│████ JC-005 ████ │
│ 🔧 Lift 2         │ ██████████ JC-002 ██████████│░░░░ FREE ░░░░░░ │
│ 🔧 Lift 3         │ ░░ FREE ░░│████████████████ JC-006 ███████████ │
│ 🎨 Paint Booth    │ ████████████████████ JC-003 ██████████████████ │
│ 🚗 Body Bay 1     │ ░░░ FREE ░░░│████████████ JC-004 █████████████ │
├───────────────────┼─────────────────────────────────────────────────┤
│ TECHNICIANS       │                                                 │
├───────────────────┼─────────────────────────────────────────────────┤
│ 👨‍🔧 Ahmed (Mech)  │ ████ JC-001 ████│███ JC-005 ███│░░ FREE ░░░░░ │
│ 👨‍🔧 Khalid (Mech) │ ██████████ JC-002 ██████████│░░░░ FREE ░░░░░░ │
│ 👨‍🔧 Omar (Elec)   │ ░░░ FREE ░░░│██████ JC-006 ██████│░░ FREE ░░░ │
│ 👨‍🔧 Faisal (Body) │ ░░░░░░░░░░░░│████████████ JC-004 █████████████ │
│ 🎨 Saeed (Paint)  │ ████████████████████ JC-003 ██████████████████ │
└───────────────────┴─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│ 📋 Pending Jobs (Drag to assign to bay/technician)                 │
├─────────────────────────────────────────────────────────────────────┤
│ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌─────────────┐ │
│ │ 🔴 JC-007    │ │ 🟡 JC-008    │ │ 🟢 JC-009    │ │ 🟡 JC-010   │ │
│ │ BMW X5      │ │ Toyota Camry │ │ Honda Accord │ │ Nissan Altima││
│ │ Engine Rep  │ │ Oil Change   │ │ Brakes       │ │ AC Repair   │ │
│ │ Est: 4h     │ │ Est: 1h      │ │ Est: 2h      │ │ Est: 3h     │ │
│ │ ⚡ Urgent   │ │ 📅 Normal    │ │ 📅 Normal    │ │ 📅 Normal   │ │
│ └──────────────┘ └──────────────┘ └──────────────┘ └─────────────┘ │
└─────────────────────────────────────────────────────────────────────┘

Color Legend:
🔴 Red = Overdue/Urgent
🟡 Yellow = Today's deadline
🟢 Green = On schedule
🔵 Blue = Completed
⬜ Gray = On hold
```

### Features:
- Drag job from pending to bay/tech timeline
- Click job to view details popup
- Right-click for quick actions (pause, reassign, mark complete)
- Filter by status, priority, service type
- Zoom in/out on timeline
- Auto-refresh every 30 seconds
- Real-time updates via WebSocket

---

## 🖨️ Print Templates

### Job Card Print
- Workshop logo and branding
- Job number, date, advisor name
- Customer details
- Vehicle details with mileage
- Customer complaint
- Technician diagnosis
- Service lines with assignments
- Parts used
- Time entries summary
- Customer signature area
- Terms and conditions

### Quote PDF
- Workshop logo and branding
- Quote number, date, valid until
- Customer and vehicle info
- Itemized services and parts
- Subtotal, tax, discount, total
- Payment terms
- Approval link QR code
- Terms and conditions

---

## 🔗 API Endpoints Overview

```
# Customers
GET/POST   /api/v1/customers/
GET/PUT/DEL /api/v1/customers/{id}/
GET        /api/v1/customers/{id}/vehicles/
GET        /api/v1/customers/{id}/jobs/
POST       /api/v1/customers/{id}/notes/

# Vehicles
GET/POST   /api/v1/vehicles/
GET/PUT/DEL /api/v1/vehicles/{id}/
POST       /api/v1/vehicles/{id}/damage-markers/
GET        /api/v1/vehicles/{id}/service-history/
POST       /api/v1/vehicles/decode-vin/

# Bays
GET/POST   /api/v1/bays/
GET/PUT    /api/v1/bays/{id}/
GET        /api/v1/bays/availability/

# Job Cards
GET/POST   /api/v1/jobs/
GET/PUT    /api/v1/jobs/{id}/
POST       /api/v1/jobs/{id}/check-in/
POST       /api/v1/jobs/{id}/status/
POST       /api/v1/jobs/{id}/assign-bay/
POST       /api/v1/jobs/{id}/assign-technician/
GET        /api/v1/jobs/{id}/timeline/

# Inspections
GET        /api/v1/inspection-templates/
POST       /api/v1/jobs/{id}/inspections/
GET/PUT    /api/v1/inspections/{id}/
POST       /api/v1/inspections/{id}/results/

# Quotes
GET/POST   /api/v1/quotes/
GET/PUT    /api/v1/quotes/{id}/
POST       /api/v1/quotes/{id}/send/
POST       /api/v1/quotes/{id}/items/
GET        /api/v1/quotes/approve/{token}/  # Public
POST       /api/v1/quotes/approve/{token}/  # Public

# Time Tracking
POST       /api/v1/time-entries/clock-in/
POST       /api/v1/time-entries/clock-out/
GET        /api/v1/time-entries/my-entries/
GET        /api/v1/technicians/{id}/timesheet/

# Quality Control
POST       /api/v1/jobs/{id}/qc/
GET/PUT    /api/v1/qc-checks/{id}/
POST       /api/v1/jobs/{id}/delivery/

# Appointments
GET/POST   /api/v1/appointments/
GET        /api/v1/appointments/available-slots/
PUT        /api/v1/appointments/{id}/

# Dashboard
GET        /api/v1/dashboard/stats/
GET        /api/v1/dashboard/gantt/
GET        /api/v1/dashboard/kpis/

# Reports
GET        /api/v1/reports/technician-performance/
GET        /api/v1/reports/bay-utilization/
GET        /api/v1/reports/job-turnaround/
```

---

## 📱 Frontend Pages

1. **Customer List** - Search, filter, paginate
2. **Customer Detail** - Info, vehicles, jobs history, notes
3. **Vehicle List** - Search by plate, VIN, customer
4. **Vehicle Detail** - Info, 5-view SVG damage marker, service history
5. **Job Card List** - Kanban or table view, filters
6. **Job Card Detail** - Full workflow, status actions
7. **Job Check-in Form** - Customer, vehicle, complaint, damage marking
8. **Inspection Form** - Dynamic checklist, photo upload
9. **Quote Builder** - Add items, calculate totals
10. **Gantt Dashboard** - Bay/tech timeline, drag-drop
11. **Technician Timesheet** - Daily/weekly view
12. **QC Form** - Checklist, road test, photos
13. **Appointment Calendar** - Week view, slot booking
14. **KPI Dashboard** - Charts, metrics

---

## ✅ Phase 2 Implementation Order

1. Database models (all tables above)
2. Customer CRUD API + frontend
3. Vehicle CRUD API + damage marker component
4. Bay management
5. Service categories/types
6. Job card API + workflow
7. Inspection system
8. Quote system with approval flow
9. Job assignment + Gantt
10. Time tracking
11. Quality control
12. Appointments
13. Dashboard + KPIs
14. Print templates (Job card, Quote PDF)
15. Notification triggers

---

**Reference Files:**
- Vehicle diagram: `/5 view 1.png`
- Architecture: `/docs/ARCHITECTURE.md`
