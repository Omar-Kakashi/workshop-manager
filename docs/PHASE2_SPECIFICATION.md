# Phase 2: Core Operations - Complete Specification

## 🎯 Overview
Phase 2 implements the core workshop operations including customer management, vehicle management, job cards, inspections, quotes, scheduling, and quality control.

This specification is **adapted for independent workshops** in the Gulf and Middle East, with flexible workflows and KPIs based on workshop size. Reference documents:
- `WORKSHOP_TIERS.md`
- `SERVICE_WORKFLOW.md`
- `KPI_REFERENCE.md`
- `GULF_ADAPTATIONS.md`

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

### Service Workflow (Operational Flow)

All job flow must follow the workflow defined in `SERVICE_WORKFLOW.md`. The 9 phases are:
1. Pre-Arrival (Appointments/Proactive)
2. Reception (Check-in)
3. Diagnosis & Pre-Inspection
4. Quote & Approval
5. Parts Planning (JIT flow)
6. Work Execution (Job Control)
7. Quality Control
8. Delivery & Handover
9. Follow-up & Retention

Each phase should map to explicit UI states, audit logs, and status transitions.

### Workshop Tier Support

System must adapt to workshop size tiers defined in `WORKSHOP_TIERS.md`:
- Micro (1-2 techs)
- Small (3-5 techs)
- Medium (6-10 techs)
- Large (11-20 techs)
- Enterprise (20+ techs)

Features, KPIs, and workflow complexity must be enabled based on tier.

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

### KPI Definitions

All KPI calculations and formulas must follow `KPI_REFERENCE.md`, including:
- Productivity, Efficiency, Utilization
- TUS per technician/stall/day
- Customer Retention Rate
- QC Pass Rate and Rework Rate
- Production Objectives & Cost of Sale (Large/Enterprise)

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

## 🎨 Gantt Dashboard - Detailed Specification

### Problem Statement (from ATcon Research)

**Medium Tier (Level 3-4):**
> "Advisors cannot see production capacity. Under pressure, they promise nothing. No one will make a commitment. Customers criticize them because they can't make a simple promise."

**Large Tier (Level 5-6):**
> "The dispatcher becomes the bottleneck. Service advisors have no vision of production capacity. Everything is promised at 5:00. The ultimate form of non-commitment is 'Call me this afternoon.'"

### Solution: Real-Time Visual Capacity Management

The Gantt Dashboard solves these problems by providing:
1. **Instant capacity visibility** - See who's free, who's busy
2. **AI-powered promise time calculator** - Realistic ETAs based on actual capacity
3. **Drag-drop visual assignment** - Intuitive job distribution
4. **Conflict detection** - Prevent overbooking
5. **Production objective tracking** - Fair work distribution

### Dashboard Components

**Tier Availability:**
- Micro: ❌ (not needed)
- Small: Basic list view only
- Medium: ✅ Full Gantt (Bay + Tech views)
- Large: ✅ Full Gantt + Groups view
- Enterprise: ✅ Full Gantt + Super Groups

**Views:**
1. **Bay Timeline** - Primary view showing bay occupancy over time
2. **Technician Timeline** - Shows tech schedules and production objectives
3. **Group View** - For Large/Enterprise with lateral/team structures

**Interactive Features:**
- Drag pending jobs to bays or technicians
- Real-time updates via WebSocket (job status, clock in/out, bay freed)
- Conflict detection (prevent overbooking)
- Smart filtering (by status, priority, bay type, technician, group)
- Capacity calculator (shows available slots, remaining capacity)
- Production objective progress bars per technician

**AI Integration:**
- Auto-suggest best technician for new jobs
- Calculate realistic promise times
- Alert on promise time breaches
- Detect idle resources
- Recommend job assignments to balance workload

---

## 🤖 AI Workshop Assistant - Managerial Analytics

### Overview

An AI-powered analytics assistant available **only to managerial roles** (Owner, Manager, Service Manager) to help analyze workshop data, identify patterns, and provide actionable insights.

**Target Users:**
- Workshop Owner (all tiers)
- Service Manager (Small+)
- General Manager (Medium+)

**Tier Availability:**
- Micro: Basic insights
- Small: ✅ Basic analytics
- Medium: ✅ Full analytics
- Large: ✅ Full analytics + predictions
- Enterprise: ✅ Full analytics + predictions + prescriptive recommendations

### Core Capabilities

#### 1. Real-Time Capacity Analysis

**What it does:**
- Monitors current bay/technician utilization
- Identifies idle resources
- Suggests optimal job assignments
- Calculates remaining daily capacity

**Example Insights:**
```
🤖 AI INSIGHTS:

Capacity Alert:
- Diagnostic Bay has been idle for 3 hours
- Recommendation: Market express diagnostics or accept walk-ins
- Potential revenue: 450-600 AED

Workload Balance:
- Omar (Electrician) is at 45% of daily objective
- Rashid (Mechanic) has been idle all morning
- Suggestion: Assign JC-010 (AC repair) to Omar or cross-train Rashid
```

#### 2. Production Objective Tracking & Alerts

**What it does:**
- Tracks each technician's progress vs daily/weekly objectives
- Identifies technicians behind schedule
- Triggers 3-day consecutive miss alerts
- Suggests corrective actions

**Example Insights:**
```
⚠️ Production Alert:

Omar Abdullah - 3 consecutive days below objective:
- Jan 28: 58% (3.2/5.5 FRH)
- Jan 29: 69% (3.8/5.5 FRH)
- Jan 30: 45% (2.5/5.5 FRH ongoing)

Possible Causes:
1. Electrical jobs taking longer than estimated
2. Insufficient job allocation
3. Waiting for diagnostic equipment

Recommended Actions:
1. Schedule 1-on-1 meeting with Omar
2. Review electrical job time estimates
3. Check diagnostic tool availability
4. Consider temporary job reallocation
```

#### 3. Promise Time & Deadline Management

**What it does:**
- Monitors jobs approaching promised deadline
- Alerts on jobs running behind
- Suggests customer communication
- Recommends rescheduling options

**Example Insights:**
```
🚨 Promise Time Alerts:

JC-002 (Mercedes) - Running 30 min behind:
- Promised: 2:00 PM
- Current estimate: 2:30 PM
- Customer: Ahmed Al-Mansoor (+971 50 123 4567)

Recommended Action:
- Call customer NOW to extend deadline
- Suggested script: "Mr. Al-Mansoor, we discovered an additional issue 
  with your transmission mount. We can complete it by 2:30 PM or you can 
  pick up today and return tomorrow. Which works better for you?"
```

#### 4. Revenue & Opportunity Analysis

**What it does:**
- Identifies revenue leaks
- Spots upselling opportunities
- Analyzes job mix profitability
- Tracks unutilized capacity costs

**Example Insights:**
```
💰 Revenue Insights:

Today's Performance:
- Current revenue: 12,450 AED (67% of daily target)
- Remaining capacity: 3-4 jobs (2-3h each)
- Revenue potential: 5,000-7,000 AED

Opportunities:
1. 3 customers due for service this week (haven't booked yet)
   - Potential: 2,400 AED
   - Action: Send reminder WhatsApp messages

2. Free inspection conversions down 15% this month
   - 12 free inspections performed, only 2 converted to paid work
   - Recommendation: Review inspection quality and advisor selling skills

3. Idle bay cost today: 890 AED (Diagnostic Bay unused)
```

#### 5. Customer Retention & Follow-up

**What it does:**
- Tracks customers who haven't returned
- Identifies at-risk customers
- Suggests proactive follow-ups
- Analyzes retention trends

**Example Insights:**
```
📊 Retention Analysis:

At-Risk Customers (Last visit > 6 months):
- 47 customers haven't returned
- Estimated lost revenue: 18,500 AED/month
- Top 10 high-value customers to contact immediately

Follow-up Opportunities:
- 23 jobs delivered this week without Quick CS survey
- 8 customers with next service due within 14 days
- 5 customers with warranty expiring soon

Recommended Actions:
1. Send "We miss you" campaign to at-risk customers
2. Automated follow-up for delivered vehicles
3. Service reminder WhatsApp for upcoming maintenance
```

#### 6. Quality Control & Rework Analysis

**What it does:**
- Tracks QC pass/fail rates by technician
- Identifies recurring quality issues
- Analyzes rework costs
- Suggests training needs

**Example Insights:**
```
🔍 Quality Insights:

QC Performance (Last 30 days):
- Overall pass rate: 87% (target: 95%)
- Rework cost: 3,450 AED

By Technician:
- Ahmed: 95% pass rate ✅
- Khalid: 82% pass rate ⚠️ (8 failures in brake jobs)
- Omar: 91% pass rate 🟢

Recommendations:
1. Khalid needs brake system training
2. Review brake job procedures
3. Consider mentor pairing: Ahmed + Khalid for next 5 brake jobs
```

#### 7. Predictive Analytics (Large/Enterprise)

**What it does:**
- Predicts tomorrow's/week's capacity needs
- Forecasts revenue based on patterns
- Suggests optimal appointment scheduling
- Identifies seasonal trends

**Example Insights:**
```
🔮 Predictions:

Tomorrow (Friday):
- Expected walk-ins: 6-8 (based on last 4 Fridays)
- Scheduled appointments: 12
- Predicted capacity utilization: 85-92%
- Recommendation: Accept 2-3 more appointments max

Next Week Forecast:
- Expected revenue: 42,000-48,000 AED
- Required technician hours: 180-200 FRH
- Current objective: 195 FRH
- Gap: On track ✅

Seasonal Pattern Detected:
- AC repair requests up 40% this week (summer approaching)
- Recommendation: Stock AC compressors and refrigerant
- Schedule AC training for general mechanics
```

#### 8. Cost of Sale & Profitability (Large/Enterprise)

**What it does:**
- Tracks weighted cost of sale
- Monitors group/team profitability
- Analyzes labor cost vs revenue
- Suggests pay structure optimizations

**Example Insights:**
```
💵 Profitability Analysis:

Cost of Sale Tracking:
- Target COS: 30%
- Actual COS: 32.5%
- Variance: +2.5% (higher than target)

Group Breakdown:
- Group A (General): 31.2% ✅
- Group B (Electrical): 38.5% ⚠️
- Group C (Body & Paint): 29.8% ✅

Issue Identified:
- Group B paying high overtime due to understaffing
- 3 electrical jobs outsourced last week (lost margin)

Recommendations:
1. Hire 1 additional electrician
2. Cross-train 1 general mechanic for basic electrical
3. Review electrical job time estimates (may be too low)
```

### AI Assistant Interface

```
┌─────────────────────────────────────────────────────────────┐
│ 🤖 AI Workshop Assistant                         [Minimize] │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ 💡 Today's Insights (4):                                    │
│                                                             │
│ 1. ⚠️ Production Alert: Omar 3 days below objective        │
│    [View Details] [Schedule Meeting]                       │
│                                                             │
│ 2. 💰 Revenue Opportunity: 890 AED idle capacity today     │
│    [View Suggestions]                                       │
│                                                             │
│ 3. 📊 47 at-risk customers (6+ months no visit)            │
│    [Start Campaign]                                         │
│                                                             │
│ 4. 🔍 Khalid: 82% QC rate (below 95% target)               │
│    [Training Needed]                                        │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐│
│ │ Ask me anything about your workshop...                  ││
│ │ [                                                      ] ││
│ │ Examples:                                                ││
│ │ • "Show me this week's revenue vs target"               ││
│ │ • "Which technician is most profitable?"                ││
│ │ • "Why is Omar behind on objectives?"                   ││
│ │ • "What jobs should I take next?"                       ││
│ └─────────────────────────────────────────────────────────┘│
│                                                             │
│ [View Full Analytics Dashboard]                            │
└─────────────────────────────────────────────────────────────┘
```

### Conversational AI Examples

**Question:** "Why is Omar behind on objectives?"

**AI Response:**
```
📊 Analysis for Omar Abdullah (Electrician):

Performance:
- Last 3 days: 45%, 69%, 58% of objective
- Target: 5.5 FRH/day
- Actual avg: 3.5 FRH/day

Root Causes Identified:
1. Job allocation: Only 4 jobs assigned (should be 6-7)
   - You're under-utilizing Omar's capacity

2. Job complexity: 2 of 4 jobs were complex diagnostics
   - Estimated 2h each, actual time 3.5h average
   - Time estimates may be too optimistic

3. Parts delays: 2 jobs paused waiting for parts (total 4.5h lost)
   - AC compressor delayed 2 days
   - Diagnostic tool unavailable

Recommendations:
1. Assign Omar 2 more jobs today to catch up
2. Review electrical diagnostic time estimates (+30%)
3. Keep AC compressors in stock (high demand now)
4. Order second diagnostic scanner
```

**Question:** "What jobs should I take next?"

**AI Response:**
```
🎯 Job Recommendations (Next 2-3 hours):

Based on:
- Current capacity: 4 free bays, 3 available techs
- Remaining daily objective: 10.8 FRH needed
- Time remaining: 4.5 hours until close

Recommended Job Mix:
1. 2x Oil change (1h each) → Rashid
   - Revenue: 400 AED
   - Helps hit quick lube objective

2. 1x Brake service (2h) → Ahmed  
   - Revenue: 950 AED
   - Ahmed needs 1.8 FRH to meet objective

3. 1x AC repair (2.5h) → Omar
   - Revenue: 1,200 AED
   - Omar needs 3 FRH to meet objective

Total Impact:
- Revenue: 2,550 AED
- FRH: 6.5 (meets 60% of remaining objective)
- Capacity used: 3 bays, 3 techs
- Still leaves 1 bay for emergencies

Alternative: Take 1 more brake job (2h) to reach 95% objective
```

### AI Data Sources

The AI assistant analyzes:
- Real-time job status and timelines
- Technician production objectives and actuals
- Historical performance patterns
- Customer retention data
- QC pass/fail rates
- Revenue and profitability metrics
- Bay and equipment utilization
- Parts availability and delays
- Seasonal and time-of-day trends
- Industry benchmarks (from KPI reference)

### Privacy & Access Control

**Role-Based Access:**
- Owner: Full access to all insights
- Manager: All operational insights, limited financial
- Service Manager: Operational insights only
- Advisors/Techs: ❌ No access (managerial level only)

**Data Privacy:**
- All data stays within tenant database
- No cross-tenant data sharing
- GDPR/privacy compliant
- Audit log for AI queries

---

## 🗄️ Database Schema

### AI Analytics Tables

```python
# ai_insight
- id
- tenant_id (FK)
- insight_type (capacity/production/revenue/quality/retention/prediction)
- severity (info/warning/critical)
- title
- description
- data (JSON - supporting metrics)
- recommendations (JSON array)
- created_at
- expires_at
- is_read
- is_dismissed
- dismissed_by (FK)
- dismissed_at

# ai_query_log
- id
- tenant_id (FK)
- user_id (FK)
- query_text
- response_text
- response_data (JSON)
- processing_time_ms
- created_at

# ai_recommendation_action
- id
- insight_id (FK)
- action_type (call_customer/schedule_meeting/send_campaign/assign_job)
- action_status (pending/completed/dismissed)
- action_data (JSON)
- executed_by (FK)
- executed_at
```

### Tenant Profile & Regional Settings
```python
# tenants_workshop_profile
- id
- tenant_id (FK)
- workshop_tier (micro/small/medium/large/enterprise)
- tier_override (bool)
- technician_count
- bay_count
- advisor_count
- organization_type (simple/two_step/lateral_group/simple_group/team/super_group)
- uses_dispatcher, uses_foreman, uses_group_leaders
- uses_production_objectives, uses_team_pay
- enable_qc_workflow, enable_inspections
- enable_appointments, enable_gantt
- created_at, updated_at

# tenants_regional_settings
- id
- tenant_id (FK)
- country_code, city, timezone
- currency_code
- vat_rate, vat_registration_number, vat_registration_date
- work_week_start, work_week_end
- weekend_days (JSON)
- work_start_time, work_end_time
- break_start_time, break_end_time
- primary_language, secondary_language
- rtl_enabled
- date_format, time_format, show_hijri_date
- use_arabic_numerals
- available_titles (JSON)
- invoice_language, show_amount_in_words, show_qr_code
- ramadan_mode_enabled
- created_at, updated_at
```

### Customers Module
```python
# customers_customer
- id (UUID)
- customer_number (unique, auto-generated)
- customer_type (individual/company)
- title (Mr/Mrs/Eng/Sheikh - regional)
- first_name, last_name
- father_name (optional, for Arabic naming)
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

# customers_retention_tracking
- id, customer_id (FK), vehicle_id (FK)
- last_visit_date
- visits_last_12_months
- is_active (visited within 12 months)
- next_service_due
- reminder_sent_at
```

### Vehicles Module
```python
# vehicles_vehicle
- id (UUID)
- customer_id (FK)
- make, model, year
- vin, license_plate (unique per tenant)
- color, engine_type, transmission, fuel_type
- body_type, trim, origin_region (GCC/US/EU/JP)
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
- is_express_job (bool, default False)
- express_target_minutes (default 60)
- tier_snapshot (micro/small/medium/large/enterprise)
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

# operations_quick_cs_survey
- id, job_id (FK)
- q1_advisor_satisfaction (1-5)
- q2_requests_completed (1-5)
- q3_wait_time_acceptable (1-5)
- q4_promise_time_met (1-5)
- q5_explanation_clear (1-5)
- overall_score (calculated avg)
- customer_comment (text)
- submitted_at
- submitted_via (whatsapp/sms/portal)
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
- assignment_group_id (FK nullable)  # for group or team assignments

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

# operations_production_group
- id, name
- group_type (lateral/simple/team/super_simple/super_lateral/super_team)
- group_leader_id (FK)
- lead_technician_id (FK)
- production_unit_leader_id (FK)
- senior_advisor_id (FK)
- junior_advisor_id (FK)
- assigned_bays (M2M)
- max_technicians
- is_active

# operations_group_membership
- id, group_id (FK)
- technician_id (FK)
- role (leader/lead_tech/technician/apprentice)
- pay_rate
- override_rate
- joined_at, left_at
- is_active

# operations_production_objective
- id, technician_id (FK), group_id (FK nullable)
- period_type (daily/weekly/monthly)
- period_date
- target_frh, target_units, target_revenue
- actual_frh, actual_units, actual_revenue
- productivity_percentage
- is_met
- consecutive_misses
- call_in_triggered, call_in_date, call_in_notes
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

# inventory_parts_tracking
- id, request_id (FK)
- phase (availability/ordered/confirmed/transit/received/issued)
- timestamp
- notes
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

# Workshop Profile & Tier
GET        /api/v1/workshop/profile/
PUT        /api/v1/workshop/profile/
GET        /api/v1/workshop/tier/

# Groups & Production Objectives
GET/POST   /api/v1/production-groups/
GET/PUT    /api/v1/production-groups/{id}/
POST       /api/v1/production-groups/{id}/members/
GET/POST   /api/v1/production-objectives/
GET/PUT    /api/v1/production-objectives/{id}/

# Quick CS Survey
POST       /api/v1/jobs/{id}/quick-cs/
GET        /api/v1/jobs/{id}/quick-cs/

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

16. Workshop tier profile + auto-classification
17. Production groups + objectives (Large/Enterprise)
18. Quick CS survey + retention tracking
19. JIT parts tracking (flow-based)

---

**Reference Files:**
- Vehicle diagram: `/5 view 1.png`
- Architecture: `/docs/ARCHITECTURE.md`
- Tiering: `/docs/WORKSHOP_TIERS.md`
- Workflow: `/docs/SERVICE_WORKFLOW.md`
- KPIs: `/docs/KPI_REFERENCE.md`
- Gulf Adaptations: `/docs/GULF_ADAPTATIONS.md`
