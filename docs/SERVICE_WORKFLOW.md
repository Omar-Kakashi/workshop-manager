# Service Workflow (Independent Workshops)

## 📋 Overview

This document defines the end-to-end operational workflow for independent workshops in the Gulf and Middle East. It merges the Toyota KPI process, Nissan service operations, and the Service Job Flow (JIT parts) into a unified flow that fits non-dealer workshops.

The goal is **world-standard workflow** while remaining **flexible by workshop size**.

---

## 🧭 Workflow Phases

### Phase A: Pre-Arrival (Appointments / Proactive Contact)

**Who:** Service Advisor / Owner

**When:** Before vehicle arrives

**Core Tasks:**
- Capture appointment details (service category, customer concerns)
- Validate vehicle record or create a new one
- Pre-check parts availability for planned work
- Confirm ETA with customer
- Send reminder (WhatsApp/SMS)

**App Components:**
- Appointment Calendar
- Customer/Vehicle lookup
- Parts availability check
- Appointment confirmation log

**Statuses:**
- appointment_created
- appointment_confirmed
- appointment_reconfirmed (24h before)

---

### Phase B: Arrival & Reception (Check-in)

**Who:** Service Advisor / Reception

**Core Tasks:**
- Verify customer and vehicle
- Capture complaints (customer words)
- Capture odometer + fuel level
- Identify valuables (customer declaration)
- Inspect and mark damage on 5-view SVG
- Capture photos/videos
- Customer signature on check-in

**App Components:**
- Check-in form
- Damage marker (5-view)
- Media upload
- Digital signature

**Statuses:**
- checked_in

---

### Phase C: Diagnosis & Pre-Inspection

**Who:** Technician / Inspector

**Core Tasks:**
- Perform quick or full inspection checklist
- Capture findings with photos
- Record technician diagnosis
- Auto-generate quote items from findings

**App Components:**
- Inspection checklist
- Technician notes
- Quote builder

**Statuses:**
- pre_inspection

---

### Phase D: Quote & Approval

**Who:** Service Advisor

**Core Tasks:**
- Build quote (labor, parts, sublet)
- Apply markup and discounts
- Send approval link (WhatsApp/SMS)
- Track partial approval
- Apply approval thresholds

**App Components:**
- Quote builder
- Approval link with token
- Approval log

**Statuses:**
- quote_sent
- waiting_approval
- approved / rejected

---

### Phase E: Parts Planning & Ordering (JIT Flow)

**Who:** Parts Coordinator / Advisor

**Core Tasks:**
- Check stock vs required parts
- Confirm availability with supplier
- Order urgent parts if needed
- Track ETA and deliveries

**App Components:**
- Parts request
- Supplier ETA tracking
- Parts issue/return
- JIT parts workflow tracker

**Statuses:**
- parts_ordering
- waiting_parts

**Workflow Path (based on Service Job Flow):**

```
Appointment → Parts Availability Inquiry → Confirmation →
Vehicle Arrival → Diagnosis → Additional Parts Request →
Parts Preparation → Picking → Handover → Completion
```

---

### Phase F: Work Execution (Job Control)

**Who:** Technicians / Group Leader / Foreman

**Core Tasks:**
- Assign technician(s) and bay
- Track job start/stop time
- Update status in real time
- Record actual labor time

**App Components:**
- Job assignment (Gantt)
- Time tracking
- Technician status

**Statuses:**
- in_progress
- work_completed

---

### Phase G: Quality Control

**Who:** QC Inspector / Foreman

**Core Tasks:**
- Run QC checklist
- Road test if required
- Capture QC photos
- Fail/Pass

**App Components:**
- QC checklist
- QC photo uploads
- QC status log

**Statuses:**
- quality_check
- work_completed (if failed → return)

---

### Phase H: Delivery & Handover

**Who:** Service Advisor / Cashier

**Core Tasks:**
- Final invoice generation
- Payment collection
- Handover checklist (keys, docs)
- Final customer signature

**App Components:**
- Invoice
- Payment
- Delivery checklist
- Customer signature

**Statuses:**
- ready
- delivered

---

### Phase I: Follow-up & Retention

**Who:** Service Advisor / CRM

**Core Tasks:**
- Send Quick CS survey (5 questions)
- Capture customer feedback
- Record next service reminder
- Flag retention risk

**App Components:**
- Quick CS survey
- Customer retention tracking
- Reminder scheduling

---

## 🔁 Core Status Flow

```
pending → checked_in → pre_inspection → quote_sent →
waiting_approval → approved → parts_ordering → in_progress →
work_completed → quality_check → ready → delivered

Additional: on_hold, waiting_parts, cancelled
```

---

## 🔄 Alternate Flows

### Supplementary Quote Flow

1. Technician finds hidden damage
2. Work stops on affected area
3. Supplementary quote created
4. Customer approves/rejects
5. Resume work or cancel that line

### Walk-In Flow (No Appointment)

```
Walk-in → Reception → Check-in → Diagnosis → Quote → Approval → Work
```

### Express Maintenance Flow (60-minute)

```
Reception → Quick Inspection → Minor Service → Quick QC → Delivery
```

---

## 🧩 Workflow by Workshop Tier

| Phase | Micro | Small | Medium | Large | Enterprise |
|------|-------|-------|--------|-------|------------|
| Appointment | Optional | ✅ | ✅ | ✅ | ✅ |
| Reception | ✅ | ✅ | ✅ | ✅ | ✅ |
| Pre-Inspection | Optional | ✅ | ✅ | ✅ | ✅ |
| Quote Approval | ✅ | ✅ | ✅ | ✅ | ✅ |
| Parts Planning | Basic | ✅ | ✅ | ✅ | ✅ |
| Job Control | Basic | ✅ | ✅ | ✅ | ✅ |
| Quality Control | ❌ | Optional | ✅ | ✅ | ✅ |
| Delivery | ✅ | ✅ | ✅ | ✅ | ✅ |
| Follow-up | Optional | ✅ | ✅ | ✅ | ✅ |

---

## 📌 Roles by Phase

| Phase | Primary Role | Backup Role |
|-------|--------------|-------------|
| Appointment | Advisor | Owner |
| Reception | Advisor | Owner |
| Diagnosis | Technician | Foreman |
| Quote | Advisor | Manager |
| Parts | Parts Coordinator | Advisor |
| Work | Technician | Group Leader |
| QC | QC Inspector | Foreman |
| Delivery | Advisor/Cashier | Owner |
| Follow-up | Advisor | CRM |

---

## 🔗 References

- Toyota Service KPI Definition (2006)
- Nissan Service Operations Manual (05_Service_Operation.txt)
- Service Job Flow (Just-In-Time Parts Operations)
- ATcon Evolution of Traditional Service Departments (2008)
